# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：[產品規格](project/specs/001-connect-four-online/spec.md)、[介面盤點](project/specs/001-connect-four-online/plan.md)、[技術研究](project/specs/001-connect-four-online/research.md) §2–4、[技術堆疊](project/specs/001-connect-four-online/techstack.md)、[HTTP 合約](project/specs/001-connect-four-online/contracts/openapi.yaml)、[資料模型](project/specs/001-connect-four-online/data/data-model.dbml)、[畫面規劃](project/specs/001-connect-four-online/ui/plan.md) §2–5。沒有獨立通知端點。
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
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data-model.dbml d2_game | US1、US2 | 後端 |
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
| `OnlineRoomStore.savedGame`、`moves`、`members` | D1、D2、D3 | 只讀已提交棋步、結果、席位和時間（research.md §3 的 SELECT 摘錄） | 無公開唯讀已保存房間狀態字串或房內訊息；讀取不會執行目標業務命令 |
| O1、O2、O5 菜單、入房、棋盤及回合路徑 | F1、F2 | 雙頁操作、重排回應、可見結果、兩既有模式與配色 | 私有資料、鎖競爭執行順序 |
| O3 斷線、原頁返回與離房 | F3 | 續局及終局顯示、兩頁鎖盤 | 縮小到命令交易的寫入歸因 |
| O4 原席聊天及送出操作 | F4 | 兩頁作者與純文字、回饋及訊息顯示 | 交易回滾與期限裁定寫入者 |

期限語意依 FR-009、FR-010、OpenAPI 全域 §info.description 及各命令說明：5 秒暫離、30 秒到期，等於門檻已生效；落子拒絕只約束棋步，應有的等待或裁定仍須在相關請求回覆前完成。僅同步續期。對於同時到期，已確認勝負不再改寫。

### 期限操作的公開候選

準入與準備僅用於建立前提。下列選擇沿用 FR-008～FR-011、FR-016、OpenAPI `info.description` 及各 operation、plan.md 的 B3 定時評估、research.md §2–4 及其本地參考宣告。期限計算沿用同一原玩家、房及最後在線值。已確定終局保持原裁定。

| 目標效果 | 執行者候選與選擇 | 首次取證與限制 |
| --- | --- | --- |
| 合法輪次的落子在原期限上評估並提交結果 | B2 HTTP、`OnlineRoomService.play`、`OnlineRoomStore.play`、O2。保留 BE-21～24、30 的原 Bearer／房號／預期 HTTP。DB-07～09 用原會員摘要、原棋局與當前手數進入 Store 命令，逐列驗在隔離情境下的拒絕及可讀保存效果。BE-31 已有先同步建立暫停再拒絕的保護。 | 首先讀命令回傳與 `savedGame`／`members`。有效玩家的 GAME_PAUSED 能證明拒絕原因，無法單獨證明已保存 room.status。O2 的 UI 會鎖定不合法的操作，不能用於送出同一請求；同步另會續期。 |
| 認證成員離開前按原期限處理，符合資格才移除有效席 | B3 HTTP、`OnlineRoomService.leave`、`OnlineRoomStore.leave`、O3。BE-25～29 保留公開 HTTP 和原角色，DB-10～12、DB-19 用相同資格取得交易結果與首讀有效席，含在線者離開時先確定逾時勝方，以及仍可返回者離開時的認輸。BE-32、FE-08 保護正常在線認輸及顯示。 | 首先讀 `savedGame`／`members`。移除活躍席後無法再以此公開查詢看該離房者的歷史最後在線。O3 需要確認及前景同步，不能保證第一位寫入者。 |
| 真正同步刷新尚可返回的原席，或只向已過期原席回報等待／終局 | B3 HTTP、`OnlineRoomService.sync`、`OnlineRoomStore.sync`、O3 前景與重整。DB-05／06 沿用既有暫離及期限前復原保護。DB-13～16 補上原過期者與仍可返回者在錯開期限的角色分支。BE-33／34、BE-50～52 和 FE-07／09 留住 HTTP 身分、重啟及可見結果。 | Store 回傳可見 room.status，首讀 `members`／`savedGame` 可確認續期與保存結果；HTTP snapshot 可驗 canAct。兩者的房間快照均無法獨立讀取已提交的 room.status。後續同步、定時評估可先行補寫。 |
| 房內送訊在既定期限下評估、保存裁定及訊息 | B4 HTTP、O4。參考中沒有可確認的 `OnlineRoomService`／`OnlineRoomStore` 同效送訊邊界。O4 的原席操作會接續前景同步，且不能送出 UI 已停用的過期命令。保留 BE-44～48 原角色與回應，加強首次唯讀及訊息清單；沒有可證實等價的隔離入口。 | 先讀 `savedGame`／`members` 再以有讀取資格的原席 GET messages。GET 只讀訊息。同步或排程可以補裁定，不能替 POST 寫入該則訊息；兩席皆到期時無可確認的合規唯讀訊息取證。 |
| 無人提出命令時的定時評估 | `OnlineRoomStore.assessRooms(Clock)`、排程經 `rooms.assessRooms()` 的接線。DB-16～19 以獨立 Store 控制評估時點，檢查已提交裁定及終局不被覆寫。參考排程為 online profile、fixed delay 1000 ms，排程方法與 Service 同 package，摘錄未證實 Service 的該方法可作獨立公開測試入口。 | Store 首讀可歸因單次 Assess。sync、play、leave、sendMessage 都須原角色且由請求觸發，不能代替無人動作的定時處理。排程觸發與接線仍須獨立證據。 |

`OnlineRoomService.play/leave/sync` 帶 Authorization，接近原操作；參考建構式不完整，無證據可獨立建出同授權且無背景評估的服務。領域 `OnlineRoom.play/resign/finish/evaluate/checkIn` 只處理傳入的棋局／時間／角色；`snapshot/away/expired` 只能觀察或計算。這些領域方法與 Store 的 `createRoom/createGame/addMember/addMove` 等初始化或單項寫入均無法驗證同一目標命令的授權、收據及提交。Store 的命令保留已綁定的身分摘要與業務交易作為規劃斷言，HTTP 案仍驗證真實 Bearer、路由、格式與狀態碼。所有寫入功能、遷移、實際注入時鐘及接線待實作。

## 測試資料與環境

### 環境

- **資料庫**：每一案例及獨立試驗資料列用新的 Testcontainers MySQL 8.4 測試庫狀態，先套用遷移；案例結束清理容器。重啟案例在同一案例內保留原測試庫。可使公開 Store 透過其 Connections 接上同一測試庫；只有真 HTTP/畫面案例啟動應用。依 research.md §3–4。
- **時鐘**：T=2026-12-13T00:00:00Z，UTC；最後在線以微秒精度比較，5 與 30 秒均含等於。每次推進前完成前置命令；Store 只執行指定業務命令以隔離，HTTP 僅排除其他客戶端，不能假定可暫停排程。單次延遲測試以同一單調時間軸衡量，兩頁在前景且本機無額外網路延遲。
- **期限隔離**：DB-07～19 用套用遷移的個別測試庫，只以公開 Store 建立前提、執行明列命令及首讀。以公開 Connections 連入該庫，業務時鐘依案例推進並固定到命令及首讀完成。無 HTTP 應用情境、排程、前景輪詢或其他同庫客戶端。證據為 research.md §3–4、測試環境的建構及 connect 與另行啟動 HTTP 的邊界。每個資料列各建一房，前置同步完成且核對兩席時間及基準後才推時鐘。HTTP 臨界案例只送明列請求並隔離其他客戶，排程可能在建立前提後、目標命令前或首讀前寫入，故只驗整合結果。全程以首份回應與首讀比較，不等待重試。
- **先手**：一般固定小明（資料層索引 0），對照 case BE-05 另指定小華。分頁憑證、房碼及 HTTP 會員／房間／棋局識別從建立結果或該原分頁取得。房碼樣例用於不存在資料，不代替實際產生值。
- **身分與參數**：小明、小華、小美各用各自原 Bearer。JSON 的 {roomId} 取房間回應；{code} 與 {gameId} 分別取建房及開局回應，代入後才送出。資料層不足以測真實憑證解析，Store 使用分別綁在三個合法測試身分上的確定摘要（32 bytes，分別全 0x11、0x22、0x33）。資料層已知 UUID 尾碼用 101（房 A）、102（小明）、103（小華）、104（小美），其餘位元同 O1 格式。On 為 UUID `00000000-0000-4000-8000-` 接 12 位十進位 n；Hn 為本案例不變的 32 bytes（每 byte 用 n），重送沿用原摘要。
- **瀏覽器**：Playwright Chromium 的兩位房客及房外訪客各用獨立情境；前端測試埠 5194，後端 8194（research.md §2、§4）。舊盤案例留存公開的 HTTP 回應，再以明確的送達順序控制前端的首次觀測。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 資料層單席 | ROOM01；小明紅方 | public registerRoom(房 A, ROOM01, 小明, 小明摘要, O1, H1, T) | US1 DB-01 之後 |
| 資料層雙席 | 同房小明及小華 | 資料層單席後，小華持原摘要以 O2、H2 在 T 呼叫 joinRoom | US1 DB-02 之後 |
| 資料層空盤 | 小明先手，空棋盤 | 資料層雙席後，兩人依序用 O4、O5 與對應摘要 ready，先手索引 0 | US1 DB-03 之後 |
| 資料層一手棋局 | 第 1 欄底列紅棋，小華下一手 | 資料層空盤後，小明用 O7、H7、gameId 在 T 呼叫 play(第 1 手，第 1 欄) | US1 DB-04 之後 |
| 資料層二手棋局 | 欄 1、2 底各一顆，小明第 3 手，兩席在 T | 資料層一手棋局後，小華用 O8、H8、原 roomId 與 gameId、turn=2、column=2、now=T 呼叫 Store play | US1 DB-04 之後 |
| 單席等候 | 小明紅方、原房碼 | 小明在 T 向 POST /api/online/rooms 送 O1 與 nickname=小明 | US1 BE-01 之後 |
| 雙席等候 | 小明與小華原席、未準備 | 單席等候後，小華以 O2、nickname=小華、原 code 送 POST /api/online/rooms/join | US1 BE-02 之後 |
| 空盤棋局 | 原房、42 空格，小明先手 | 雙席等候後，在 T 分別持 O4、O5 向 POST /api/online/rooms/{roomId}/ready 準備 | US1 BE-05 之後 |
| 房主已準備的雙席 | 小明準備，小華未準備 | 雙席等候後在 T 只由小明向 POST /api/online/rooms/{roomId}/ready 送 O4 | US1 BE-05 之後 |
| 一手棋局 | 第 1 欄底列紅，小華應走第 2 手 | 空盤棋局後，小明透過 POST /api/online/rooms/{roomId}/moves 以 O10、原 gameId、turnNumber=1、columnNumber=1 走棋 | US1 BE-07 之後 |
| 二手棋局 | 欄 1、2 底各紅黃 1 顆，小明走第 3 手 | 一手棋局後，小華用 O101、原 gameId、turnNumber=2、columnNumber=2 送 POST /api/online/rooms/{roomId}/moves | US1 BE-07 之後 |
| 六手滿欄 | 第 3 欄紅黃交替填滿，無勝負 | 空盤棋局後依次在 POST /api/online/rooms/{roomId}/moves 走欄 3 共 6 手；使用 O101 至 O106、原 gameId 及對應手數 | US1 BE-07 之後 |
| 紅方直連四前六手 | 欄 1、2 各 3 顆、無勝負 | 空盤棋局後在 POST /api/online/rooms/{roomId}/moves 依序送 1,2,1,2,1,2，O101 至 O106、原 gameId 及對應手數 | US1 BE-07 之後 |
| 七手紅方勝局 | 欄 1 底起 4 紅，欄 2 底起 3 黃 | 紅方直連四前六手後，小明向 POST /api/online/rooms/{roomId}/moves 以 O107、原 gameId、turnNumber=7、columnNumber=1 終局 | US1 BE-07 之後可建立；用 BE-14 首次驗證此已終局前提，BE-16 及 FE-01 驗證裁定 |
| 獨立雙頁 | 小明與小華各開一個前景頁，起始為模式選單 | 以兩個獨立情境開啟四子棋首頁，必要時再給小美獨立頁 | US1 FE-01 前的環境 |
| 雙頁一手棋局 | 兩頁同房及 1 手，第 1 欄底紅 | 獨立雙頁按「線上雙人」；小明填暱稱並按「建立房間」；小華填暱稱與原房碼按「加入房間」；雙方按「準備」，小明按第 1 欄 | US1 FE-01 之後 |
| 保存兩則訊息的對局 | 1 手棋與兩筆已確認訊息 | 一手棋局後在 T 由小明、小華依序向 POST /api/online/rooms/{roomId}/messages 送 O80、messageText=好 和 O81、messageText=100 個 😀 | US3 BE-38 之後 |

| 資料層對手最近在線 | 小明最後在線 T，小華最後在線 T+29 秒，棋局暫停 | 指定一手或二手資料層棋局後，小華以原摘要在 T+29 秒呼叫 Store sync，核對 paused 與兩席時間，再首讀仍 in_progress 的原棋局 | US2 DB-06 之後 |
| 資料層錯開到期 | 小明最後在線 T，小華最後在線 T+1 秒 | 指定一手或二手資料層棋局後，小華以原摘要在 T+1 秒呼叫 Store sync，取得 playing；讀兩席時間及原棋局，於下個明列命令前不再同步 | US2 DB-06 之後 |
| HTTP 對手最近在線 | 小明最後在線 T，小華最後在線 T+29 秒 | 指定一手、二手棋局或保存兩則訊息的對局後，小華於 T+29 秒持原 Bearer 發 POST sync；核對兩席時間與基準棋局 | 採用一手／二手棋局時於 US1 BE-07 之後；採用聊天棋局時於 US3 BE-38 之後 |
| HTTP 錯開到期 | 小明最後在線 T，小華最後在線 T+1 秒 | 指定一手、二手棋局或保存兩則訊息的對局後，小華於 T+1 秒持原 Bearer 發 POST sync；核對兩席時間與基準棋局 | 採用一手／二手棋局時於 US1 BE-07 之後；採用聊天棋局時於 US3 BE-38 之後 |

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
- 「有可讀原因」表示存在面向使用者的錯誤說明，固定字串只用 UI 已定字樣。「鎖定」表示全部可落子控制不可用。≤2 秒包含等於。併發合法結果集合只接受逐案列明的組合。「拒絕」在 Store 表示公開回傳未確認目標動作，並以首讀核對業務效果；不假定摘錄未定義的例外型別或 HTTP 對應。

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
- **必須不變**：result=in_progress、winnerMemberId=null，原局及席位相同。
- **預期 Red**：棋子出現在頂列，或確認後仍輪到小明。
- **需求依據**：FR-004、FR-005、US1-4

#### BE-08 併發重送同一手

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止一手併發重送造成二次換手
- **前置條件**：Fixture「空盤棋局」
- **輸入**：小明 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000011","gameId":"{gameId}","turnNumber":1,"columnNumber":1}` 以同識別及同內容併發兩次。
- **觀測通道**：兩個命令回應的收據、盤面、手數及回合，及緊接的 `OnlineRoomStore.savedGame(roomId)`，以已提交棋步重建盤面。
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
- **前置條件**：Fixture「雙頁一手棋局」；保留同房空盤回應，雙頁均已顯示 1 手。
- **輸入**：將保存的同房 0 手同步回應晚於 1 手回應交給頁面；比較同房較低版本與別房回應兩組，各自重建前提。
- **觀測通道**：受測頁面在每次交付後、下一次同步前的盤面、手數、回合與欄可用狀態。
- **預期輸出**：仍顯示 1 手、第 1 欄底紅棋；小華有權落子，小明欄位停用。
- **必須不變**：盤面、手數及目前回合等於晚到回應前。
- **預期 Red**：盤面變空或又輪到小明。
- **需求依據**：FR-004、US1-4

#### FE-03 拒絕原因在加入表單可讀

- **類型**：TDD Slice
- **介面／seam**：F1／O1
- **意圖**：防止入房遭拒後沒有可理解原因
- **前置條件**：Fixture「獨立雙頁」。已關房列以 Fixture「單席等候」後由小明以 O21 向原房 POST leave 並等成功回應；滿房列採 Fixture「雙席等候」；不存在房碼列使用獨立空測試庫。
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
- **前置條件**：Fixture「雙頁一手棋局」的建房與準備步驟，停在首手前的同房空盤且小明先手。兩頁前景連線，無額外網路延遲。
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
- **輸入**：小華以原 roomId 與小華摘要呼叫 sync，在兩個獨立房分別以固定在 T+4.999999 與 T+5.000000 秒的 Clock 呼叫。
- **觀測通道**：sync 的 Membership.room.status，隨即 `OnlineRoomStore.members(roomId)` 與 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：4.999999 秒為 playing；5 秒為 paused。小華 lastSeenAt 等於呼叫時刻。
- **必須不變**：小明 lastSeenAt=T，保存棋步為 (1,1)。
- **預期 Red**：5 秒仍為 playing。
- **需求依據**：FR-009、US2-2

#### DB-06 未到期本人同步可續原席

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止重連期限前拒絕原玩家續局
- **前置條件**：Fixture「資料層一手棋局」；於 T+28 秒小華同步，小明仍是 T。
- **輸入**：小明持原摘要在 T+29.999999 秒呼叫 sync。
- **觀測通道**：回傳 Membership.room、memberId，隨即 `OnlineRoomStore.members(roomId)` 與 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：playing；memberId 仍是小明，lastSeenAt 更新為 T+29.999999 秒。
- **必須不變**：小華 lastSeenAt=T+28 秒；棋局 ID、(1,1)、先手及 in_progress 保持。
- **預期 Red**：T+29.999999 秒已遭當作過期而不能續局。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### DB-07 落子拒絕仍提交逾時勝

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止命令拒絕落子卻漏提交已生效的逾時勝。
- **前置條件**：環境「期限隔離」及 Fixture「資料層對手最近在線」，各列獨立。
- **輸入**：使用原房與原 gameId、O61、H61、now=T+30 秒、column=3。二手棋局由小明以原摘要送 turn=3；一手棋局由小華以原摘要送 turn=2。
- **觀測通道**：單次命令回傳或拒絕，緊接第一次只讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`。完成首讀前沒有第二個命令。
- **預期輸出**：兩列都未確認棋步，首讀均為 timeout、勝方小華。
- **必須不變**：gameId、先手、原有棋步及其重建盤面和手數與基準相同。兩席會員、座位與 lastSeenAt 也與基準相同。
- **預期 Red**：任一角色的落子遭拒，首讀仍為 in_progress、勝方為空。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### DB-08 雙方到期的落子拒絕仍提交作廢

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止雙席到期時拒絕落子卻漏提交作廢。
- **前置條件**：環境「期限隔離」及 Fixture「資料層一手棋局」，兩席最後在線均為 T。
- **輸入**：小華以原摘要、原房與 gameId、O63、H63、turn=2、column=3、now=T+30 秒呼叫 play。
- **觀測通道**：單次命令回傳或拒絕，緊接第一次只讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`。完成首讀前沒有第二個命令。
- **預期輸出**：未確認棋步，首讀 void、無勝方。
- **必須不變**：gameId、先手、原有棋步及其重建盤面和手數與基準相同。兩席會員、座位與 lastSeenAt 也與基準相同。
- **預期 Red**：命令拒絕，首次結果仍為 in_progress。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### DB-09 對手仍可返回時拒絕原輪次的落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止錯開期限時的落子把仍應等待的棋局提前結案。
- **前置條件**：環境「期限隔離」及 Fixture「資料層錯開到期」，不先評估 T+6 秒的暫停。
- **輸入**：各以原房及 gameId、O64、H64、column=3、now=T+30 秒呼叫 play。一手棋局由尚可返回的小華以原摘要送 turn=2；二手棋局由已到期的小明以原摘要送 turn=3。
- **觀測通道**：單次命令回傳或拒絕，緊接第一次只讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`。完成首讀前沒有第二個命令。
- **預期輸出**：兩列均未確認棋步，首讀 in_progress、無勝方。
- **必須不變**：gameId、先手、原有棋步及其重建盤面和手數與基準相同。兩席會員、座位與 lastSeenAt 也與基準相同。
- **預期 Red**：尚可返回者送手後首讀 timeout、勝方小華，或已到期者送手後多出一手。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### DB-10 離開在資格處理前先確定已生效的逾時勝

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止離房命令漏存已生效的逾時勝。
- **前置條件**：環境「期限隔離」及 Fixture「資料層對手最近在線」的一手棋局。
- **輸入**：小明、小華各用獨立前提，以各自原摘要向同一房目標呼叫 leave(roomId, 摘要, O65, H65, Clock 固定 T+30 秒)。
- **觀測通道**：單次命令回傳或拒絕，緊接第一次只讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`。完成首讀前沒有第二個命令。
- **預期輸出**：小明的命令未確認離開，首讀仍有兩原席。小華的命令確認離開，首讀只剩小明原席。兩列首讀均為 timeout、勝方小華。
- **必須不變**：gameId、先手、原有棋步及其重建盤面和手數與基準相同。小明 lastSeenAt=T；小明被拒列的小華 lastSeenAt=T+29 秒。
- **預期 Red**：小明正確遭拒或小華成功離房，首次讀取仍 in_progress，或已生效的 timeout 被改成 resignation。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-11 雙方到期的離房拒絕仍提交作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止雙席到期時拒絕離房卻漏提交作廢。
- **前置條件**：環境「期限隔離」及 Fixture「資料層一手棋局」，兩席最後在線均為 T。
- **輸入**：小華持原摘要呼叫 leave(roomId, 小華摘要, O67, H67, Clock 固定 T+30 秒)。
- **觀測通道**：單次命令回傳或拒絕，緊接第一次只讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`。完成首讀前沒有第二個命令。
- **預期輸出**：未確認離開，首讀為 void、無勝方。
- **必須不變**：gameId、先手、原有棋步及其重建盤面和手數與基準相同。兩席會員、座位與 lastSeenAt 也與基準相同。
- **預期 Red**：離房遭拒，首讀仍為 in_progress，或加上錯誤勝方。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-12 過期者離房不能替尚可返回者提前結案

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止以過期者的離房命令提前裁定仍應等待的局。
- **前置條件**：環境「期限隔離」及 Fixture「資料層錯開到期」的一手棋局；T+1 後沒有其他寫入。
- **輸入**：小明持原摘要呼叫 leave(roomId, 小明摘要, O69, H69, Clock 固定 T+30 秒)。
- **觀測通道**：單次命令回傳或拒絕，緊接第一次只讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`。完成首讀前沒有第二個命令。
- **預期輸出**：未確認離開，首讀 in_progress、無勝方。
- **必須不變**：gameId、先手、原有棋步及其重建盤面和手數與基準相同。兩席會員、座位與 lastSeenAt 也與基準相同。
- **預期 Red**：離房遭拒但已保存 resignation、勝方小華，或原小明席消失。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-13 已到期原席只能讀仍在等待的結果

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止已到期的原席同步取得新期限。
- **前置條件**：環境「期限隔離」及 Fixture「資料層錯開到期」的一手棋局。
- **輸入**：小明持原摘要呼叫 sync(roomId, 小明摘要, Clock 固定 T+30 秒)。
- **觀測通道**：同步回傳 Membership.room.status 與 memberId，緊接 `savedGame(roomId)` 及 `members(roomId)`，之後才可另發命令。
- **預期輸出**：回傳仍為小明原識別、paused；保存 in_progress、無勝方。
- **必須不變**：gameId、先手、原有棋步及其重建盤面和手數與基準相同。兩席會員、座位與 lastSeenAt 也與基準相同。
- **預期 Red**：room.status 看似 paused，但小明 lastSeenAt 已被寫成 T+30 秒。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-14 仍可返回者真正同步而得逾時勝

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止合法返回只續期而漏提交對手的逾時裁定。
- **前置條件**：環境「期限隔離」及 Fixture「資料層錯開到期」的一手棋局。小明於 T+30 秒先做 DB-13 的已過期同步，讀完 paused、in_progress、兩席最後在線值。
- **輸入**：小華持原摘要呼叫 sync(roomId, 小華摘要, Clock 固定 T+30.999999 秒)。
- **觀測通道**：小華同步回傳與緊接 `savedGame(roomId)` 及 `members(roomId)`。
- **預期輸出**：回傳小華原席、finished；保存 timeout、勝方小華；小華 lastSeenAt=T+30.999999 秒。
- **必須不變**：gameId、先手、原有棋步及其重建盤面和手數與基準相同。小明原席與 lastSeenAt=T 不變。
- **預期 Red**：小華的時間正確刷新，首讀仍是 in_progress，或回傳 finished 而首讀沒有逾時勝。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-15 原席在第二個期限到達時同步作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止同步漏存雙方均到期應有的作廢。
- **前置條件**：環境「期限隔離」。同時到期列用 Fixture「資料層一手棋局」且兩席最後在線 T；錯開到期列用 Fixture「資料層錯開到期」的一手棋局，先按 DB-13 觀測等待。
- **輸入**：小華以原摘要同步原房，同時到期列 Clock 固定 T+30 秒，錯開到期列固定 T+31 秒。
- **觀測通道**：同步回傳 Membership.room.status、memberId，緊接 `savedGame(roomId)` 及 `members(roomId)`。
- **預期輸出**：兩列保留小華原識別，回傳 finished；首讀 void、無勝方。
- **必須不變**：gameId、先手、原有棋步及其重建盤面和手數與基準相同。兩席會員、座位與 lastSeenAt 也與基準相同。
- **預期 Red**：在小華自己的期限恰滿時仍保存 in_progress，或錯將小華續期並判勝。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-16 定時評估獨立提交到期勝

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.assessRooms`、`savedGame`、`members`
- **意圖**：防止無客戶命令時定時評估漏存應有的逾時勝。
- **前置條件**：環境「期限隔離」及 Fixture「資料層對手最近在線」的一手棋局。
- **輸入**：Clock 固定 T+30 秒，僅呼叫 assessRooms(Clock) 一次。
- **觀測通道**：單次命令回傳或拒絕，緊接第一次只讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`。完成首讀前沒有第二個命令。
- **預期輸出**：首讀 timeout、勝方小華。
- **必須不變**：gameId、先手、原有棋步及其重建盤面和手數與基準相同。兩席會員、座位與 lastSeenAt 也與基準相同。
- **預期 Red**：沒有任何客戶請求，評估後仍為 in_progress。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-17 定時評估在第二席期限到達才作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.assessRooms`、`savedGame`、`members`
- **意圖**：防止定時評估錯用第一席的期限決定雙方作廢。
- **前置條件**：環境「期限隔離」及 Fixture「資料層錯開到期」的一手棋局。
- **輸入**：同房先在 T+6 秒評估以建立暫停前提，再在 T+30 秒、T+30.999999 秒、T+31 秒各呼叫 assessRooms(該時刻 Clock) 一次，每次先讀再推時鐘。
- **觀測通道**：單次命令回傳或拒絕，緊接第一次只讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`。完成首讀前沒有下一次評估或其他命令。
- **預期輸出**：前三個讀值皆為 in_progress、無勝方；T+31 秒首讀 void、無勝方。
- **必須不變**：gameId、先手、原有棋步及其重建盤面和手數與基準相同。兩席會員、座位與 lastSeenAt 也與基準相同。
- **預期 Red**：T+30 秒提前作廢，或 T+31 秒仍保存 in_progress。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-18 定時評估不得覆寫已有勝方

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.assessRooms`、`savedGame`、`members`
- **意圖**：防止已確認的逾時勝在兩席到期後被改寫。
- **前置條件**：環境「期限隔離」及 Fixture「資料層對手最近在線」的一手棋局；T+30 秒依 DB-16 確認 timeout、小華勝。
- **輸入**：Clock 固定 T+59 秒，只呼叫一次 assessRooms(Clock)。
- **觀測通道**：單次命令回傳或拒絕，緊接第一次只讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`。完成首讀前沒有第二個命令。
- **預期輸出**：首讀仍是既定 timeout、勝方小華。
- **必須不變**：gameId、先手、原有棋步及其重建盤面和手數與基準相同。兩席會員、座位與 lastSeenAt 也與基準相同。
- **預期 Red**：首讀改為 void、無勝方。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-19 仍可返回者在暫停局離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／`OnlineRoomStore.leave`、`assessRooms`、`savedGame`、`members`
- **意圖**：防止把仍有資格的離開當成返回而錯判逾時勝。
- **前置條件**：環境「期限隔離」及 Fixture「資料層錯開到期」的一手棋局。在獨立對照列預先於 T+6 秒呼叫 assessRooms 一次建立暫停，首讀仍 in_progress 且時間不變；主列維持 T+1 後無寫入。評估能力對照 DB-16～19 與 plan.md 的 B3 定時評估。
- **輸入**：兩列小華均持原摘要呼叫 leave(roomId, 小華摘要, O68, H68, Clock 固定 T+30 秒)。
- **觀測通道**：單次命令回傳或拒絕，緊接第一次只讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`。完成首讀前沒有第二個命令。
- **預期輸出**：兩列皆確認離開，首讀為 resignation、勝方小明，且只剩小明原席。
- **必須不變**：gameId、先手、原有棋步及其重建盤面和手數與基準相同。小明 lastSeenAt=T。
- **預期 Red**：小華的離開被當成返回，首讀為 timeout、勝方小華。
- **需求依據**：FR-010、FR-016、US2-4、FR-008

#### BE-21 過期當前玩家落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`、`members`
- **意圖**：防止過期當前玩家的落子拒絕後漏存逾時勝。
- **前置條件**：環境「期限隔離」的 HTTP 規則；Fixture「二手棋局」依 Fixture「HTTP 對手最近在線」建立兩席時間。
- **輸入**：T+30 秒，小明 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000061","gameId":"{gameId}","turnNumber":3,"columnNumber":3}`。
- **觀測通道**：第一份 HTTP 回應；緊接首次唯讀 `OnlineRoomStore.savedGame(roomId)` 及 `OnlineRoomStore.members(roomId)`。先完成首讀，再允許房內同步或其他客戶請求。 對應隔離案例 DB-07。
- **預期輸出**：403、code=RECONNECT_EXPIRED；首讀 timeout、勝方小華。
- **必須不變**：gameId、先手、原有棋步及其重建盤面和手數與基準相同。兩席會員、座位與 lastSeenAt 也與基準相同。
- **預期 Red**：HTTP 仍為 403，首讀卻是 in_progress。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-22 在線當前玩家落子遇對手到期

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`、`members`
- **意圖**：防止在線當前玩家的落子拒絕後漏存逾時勝。
- **前置條件**：環境「期限隔離」的 HTTP 規則；Fixture「一手棋局」依 Fixture「HTTP 對手最近在線」建立兩席時間。
- **輸入**：T+30 秒，小華 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000062","gameId":"{gameId}","turnNumber":2,"columnNumber":3}`。
- **觀測通道**：第一份 HTTP 回應；緊接首次唯讀 `OnlineRoomStore.savedGame(roomId)` 及 `OnlineRoomStore.members(roomId)`。先完成首讀，再允許房內同步或其他客戶請求。 對應隔離案例 DB-07。
- **預期輸出**：409、code=GAME_FINISHED；首讀 timeout、勝方小華。
- **必須不變**：gameId、先手、原有棋步及其重建盤面和手數與基準相同。兩席會員、座位與 lastSeenAt 也與基準相同。
- **預期 Red**：HTTP 仍為 409，首讀卻是 in_progress。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-23 雙方到期時落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`、`members`
- **意圖**：防止雙方到期時的落子拒絕後漏存作廢。
- **前置條件**：環境「期限隔離」的 HTTP 規則；Fixture「一手棋局」，兩席 lastSeenAt=T 且未再同步。
- **輸入**：T+30 秒，小華 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000063","gameId":"{gameId}","turnNumber":2,"columnNumber":3}`。
- **觀測通道**：第一份 HTTP 回應；緊接首次唯讀 `OnlineRoomStore.savedGame(roomId)` 及 `OnlineRoomStore.members(roomId)`。先完成首讀，再允許房內同步或其他客戶請求。 對應隔離案例 DB-08。
- **預期輸出**：403、code=RECONNECT_EXPIRED；首讀 void、無勝方。
- **必須不變**：gameId、先手、原有棋步及其重建盤面和手數與基準相同。兩席會員、座位與 lastSeenAt 也與基準相同。
- **預期 Red**：HTTP 仍為 403，首次保存結果是 in_progress。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### BE-24 尚未到期的離線當前玩家落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`、`members`
- **意圖**：防止尚可返回的離線當前玩家落子時被當成返回。
- **前置條件**：環境「期限隔離」的 HTTP 規則；Fixture「一手棋局」依 Fixture「HTTP 錯開到期」建立兩席時間。
- **輸入**：T+30 秒，小華 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000064","gameId":"{gameId}","turnNumber":2,"columnNumber":3}`。
- **觀測通道**：第一份 HTTP 回應；緊接首次唯讀 `OnlineRoomStore.savedGame(roomId)` 及 `OnlineRoomStore.members(roomId)`。先完成首讀，再允許房內同步或其他客戶請求。 對應隔離案例 DB-09。
- **預期輸出**：409、code=GAME_PAUSED；首讀 in_progress、無勝方。
- **必須不變**：gameId、先手、原有棋步及其重建盤面和手數與基準相同。兩席會員、座位與 lastSeenAt 也與基準相同。
- **預期 Red**：小華送手後收到非 GAME_PAUSED 的結果，首讀小華時間為 T+30 秒且已判 timeout。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-25 已過期者離房仍須逾時裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame`、`members`
- **意圖**：防止過期原席的離房拒絕後漏存逾時勝。
- **前置條件**：環境「期限隔離」的 HTTP 規則；Fixture「一手棋局」依 Fixture「HTTP 對手最近在線」建立兩席時間。
- **輸入**：T+30 秒，小明 呼叫 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000065"}`。
- **觀測通道**：第一份 HTTP 回應；緊接首次唯讀 `OnlineRoomStore.savedGame(roomId)` 及 `OnlineRoomStore.members(roomId)`。先完成首讀，再允許房內同步或其他客戶請求。 對應隔離案例 DB-10。
- **預期輸出**：403、code=RECONNECT_EXPIRED；首讀 timeout、勝方小華。
- **必須不變**：gameId、先手、原有棋步及其重建盤面和手數與基準相同。兩席會員、座位與 lastSeenAt 也與基準相同。
- **預期 Red**：HTTP 仍為 403，首讀是 in_progress。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-26 在線者離房遇對手到期

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame`、`members`
- **意圖**：防止在線者在對手到期時離開而漏存逾時勝。
- **前置條件**：環境「期限隔離」的 HTTP 規則；Fixture「一手棋局」依 Fixture「HTTP 對手最近在線」建立兩席時間。
- **輸入**：T+30 秒，小華 呼叫 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000066"}`。
- **觀測通道**：第一份 HTTP 回應；緊接首次唯讀 `OnlineRoomStore.savedGame(roomId)` 及 `OnlineRoomStore.members(roomId)`。先完成首讀，再允許房內同步或其他客戶請求。 對應隔離案例 DB-10。
- **預期輸出**：200；首讀 timeout、勝方小華；有效席恰有小明。
- **必須不變**：gameId、先手、原有棋步及其重建盤面和手數與基準相同。小明的原席及 lastSeenAt=T 保持。
- **預期 Red**：HTTP 仍為 200，首讀 in_progress，或小華離開後改判 resignation、小明勝。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-27 雙方到期時離房

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame`、`members`
- **意圖**：防止雙席到期的離房拒絕後漏存作廢。
- **前置條件**：環境「期限隔離」的 HTTP 規則；Fixture「一手棋局」，兩席 lastSeenAt=T 且未再同步。
- **輸入**：T+30 秒，小華 呼叫 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000067"}`。
- **觀測通道**：第一份 HTTP 回應；緊接首次唯讀 `OnlineRoomStore.savedGame(roomId)` 及 `OnlineRoomStore.members(roomId)`。先完成首讀，再允許房內同步或其他客戶請求。 對應隔離案例 DB-11。
- **預期輸出**：403、code=RECONNECT_EXPIRED；首讀 void、無勝方。
- **必須不變**：gameId、先手、原有棋步及其重建盤面和手數與基準相同。兩席會員、座位與 lastSeenAt 也與基準相同。
- **預期 Red**：HTTP 仍為 403，首讀 in_progress。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-28 尚未到期的離線玩家從暫停局離開

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame`、`members`
- **意圖**：防止把仍有資格的離開當成返回並判逾時勝。
- **前置條件**：環境「期限隔離」的 HTTP 規則；Fixture「一手棋局」依 Fixture「HTTP 錯開到期」建立兩席時間。在各自最後在線已達 5 秒、小明已到期而小華仍有資格時送出；HTTP 架構無法指定由誰先保存暫停。
- **輸入**：T+30 秒，小華 呼叫 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000068"}`。
- **觀測通道**：第一份 HTTP 回應；緊接首次唯讀 `OnlineRoomStore.savedGame(roomId)` 及 `OnlineRoomStore.members(roomId)`。先完成首讀，再允許房內同步或其他客戶請求。 對應隔離案例 DB-19。
- **預期輸出**：200；首讀 resignation、勝方小明；有效席恰有小明。
- **必須不變**：gameId、先手、原有棋步及其重建盤面和手數與基準相同。小明的原席及 lastSeenAt=T 保持。
- **預期 Red**：小華仍收到 200，首讀卻是 timeout、勝方小華。
- **需求依據**：FR-010、FR-016、US2-4、FR-008

#### BE-29 過期者離房時對手還有返回時間

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame`、`members`
- **意圖**：防止過期者以離房提前裁定仍應等待的棋局。
- **前置條件**：環境「期限隔離」的 HTTP 規則；Fixture「一手棋局」依 Fixture「HTTP 錯開到期」建立兩席時間。
- **輸入**：T+30 秒，小明 呼叫 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000069"}`。
- **觀測通道**：第一份 HTTP 回應；緊接首次唯讀 `OnlineRoomStore.savedGame(roomId)` 及 `OnlineRoomStore.members(roomId)`。先完成首讀，再允許房內同步或其他客戶請求。 對應隔離案例 DB-12。
- **預期輸出**：403、code=RECONNECT_EXPIRED；首讀 in_progress、無勝方。
- **必須不變**：gameId、先手、原有棋步及其重建盤面和手數與基準相同。兩席會員、座位與 lastSeenAt 也與基準相同。
- **預期 Red**：HTTP 仍為 403，首讀已有 resignation。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-30 過期當前玩家落子時對手還可返回

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`、`members`
- **意圖**：防止到期的當前玩家用落子替仍應等待的棋局提前判勝。
- **前置條件**：環境「期限隔離」的 HTTP 規則；Fixture「二手棋局」依 Fixture「HTTP 錯開到期」建立兩席時間。
- **輸入**：T+30 秒，小明 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000070","gameId":"{gameId}","turnNumber":3,"columnNumber":3}`。
- **觀測通道**：第一份 HTTP 回應；緊接首次唯讀 `OnlineRoomStore.savedGame(roomId)` 及 `OnlineRoomStore.members(roomId)`。先完成首讀，再允許房內同步或其他客戶請求。 對應隔離案例 DB-09。
- **預期輸出**：403、code=RECONNECT_EXPIRED；首讀 in_progress、無勝方。
- **必須不變**：gameId、先手、原有棋步及其重建盤面和手數與基準相同。兩席會員、座位與 lastSeenAt 也與基準相同。
- **預期 Red**：HTTP 仍為 403，首讀卻是 timeout、勝方小華。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-31 5 秒暫停拒絕合法輪次的落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止對手剛達暫離門檻仍接受己方落子
- **前置條件**：環境「時鐘」與Fixture「一手棋局」；兩席於 T 均在線。
- **輸入**：在 T+5 秒小華先同步，接著仍在 T+5 秒送 `{"operationId":"00000000-0000-4000-8000-000000000074","gameId":"{gameId}","turnNumber":2,"columnNumber":2}`。
- **觀測通道**：先以 sync 回應確認本情境已暫停，再讀 moves HTTP 回應及緊接的 `OnlineRoomStore.savedGame(roomId)`。此案以已暫停的前提驗拒絕，排程或前置同步皆可先建立暫停。
- **預期輸出**：sync 顯示 paused、小明 presence=away；moves 為 409、code=GAME_PAUSED。
- **必須不變**：同局已保存棋步序列、先手、result 與勝方等於送出前基準；以棋步重建的盤面及手數相同。
- **預期 Red**：sync 已顯示 paused，moves 仍成功並保存第 2 顆棋。
- **需求依據**：FR-009、US2-2

#### BE-32 主動認輸及重送

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止對局中的離開漏存對手獲勝
- **前置條件**：Fixture「一手棋局」
- **輸入**：小明 呼叫 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000075"}`；首次持久讀後原憑證以同操作 ID 重送。
- **觀測通道**：兩次 leave HTTP 回應及各自緊接的 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`；固定 T，在首讀後才重送。
- **預期輸出**：兩次 200，原離房收據相同，重送回應 room=null。首次及重送後均保存 resignation、勝方小華；兩次首讀的有效席恰有小華。
- **必須不變**：保存棋步仍為 (1,1)，先手仍為小明；小華識別、座位與 lastSeenAt=T 保持。
- **預期 Red**：200 及收據均正確，但首次讀取為 in_progress 或小明仍有有效席。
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
- **預期 Red**：原小明的同步仍接受憑證，卻把服務重啟前已確認的 1 手回成空盤，或取得新席位。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-34 31 秒才回來不能重設原結局

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止已作廢棋局在服務重啟後被重新啟用
- **前置條件**：環境「時鐘」及 Fixture「一手棋局」；兩席最後在線 T，在 T+30 秒由小華持原 Bearer 同步，立即唯讀確認已保存 void、無勝方及兩席時間仍是 T，然後停止服務。此同步僅建立本案的已裁定前提，無人同步時的作廢由隔離 Store 案驗。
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
- **輸入**：併發送小明 `{"operationId":"00000000-0000-4000-8000-000000000078","gameId":"{gameId}","turnNumber":7,"columnNumber":1}` 與小明 `{"operationId":"00000000-0000-4000-8000-000000000079"}` 離房。
- **觀測通道**：兩個 HTTP 回應及其後 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：只接受兩組可觀測結果。(1) 保存 7 手，裁定 connect_four、小明勝，且落子成功。(2) 保存 6 手，裁定 resignation、小華勝，且落子未成功。任何成功回傳的終局結果均與保存的單一裁定一致。
- **必須不變**：首 6 手棋步、棋局 id、先手相同。
- **預期 Red**：持久儲存同時有第 7 手與 resignation，或先回勝方小明後保存勝方小華。
- **需求依據**：FR-006、FR-008、FR-016

#### BE-50 錯開期限時已到期原身分同步只取得等待

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、`savedGame`、`members`
- **意圖**：防止原已到期憑證同步後仍具操作資格。
- **前置條件**：環境「期限隔離」的 HTTP 規則；Fixture「一手棋局」及「HTTP 錯開到期」。
- **輸入**：小明在 T+30 秒以原 Bearer 向原 roomId 送 `POST /api/online/rooms/{roomId}/sync`，沒有 request body。
- **觀測通道**：第一份 HTTP 回應；緊接首次唯讀 `OnlineRoomStore.savedGame(roomId)` 及 `OnlineRoomStore.members(roomId)`。先完成首讀，再允許房內同步或其他客戶請求。 對應隔離案例 DB-13。
- **預期輸出**：200；同房同局、youMemberId=小明、status=paused、canAct=false；保存 in_progress、無勝方。
- **必須不變**：gameId、先手、原有棋步及其重建盤面和手數與基準相同。兩席會員、座位與 lastSeenAt 也與基準相同。
- **預期 Red**：回傳 paused 但 canAct=true，或首讀小明 lastSeenAt=T+30 秒。
- **需求依據**：FR-010、US2-4

#### BE-51 對手到期後仍有資格的原席返回確定勝方

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、`savedGame`、`members`
- **意圖**：防止在第二個期限前返回仍無逾時勝。
- **前置條件**：環境「期限隔離」的 HTTP 規則；Fixture「一手棋局」及「HTTP 錯開到期」。先以 BE-50 的步驟及首讀建立等待。
- **輸入**：小華在 T+30.999999 秒以原 Bearer 向原 roomId 送 `POST /api/online/rooms/{roomId}/sync`，沒有 request body。
- **觀測通道**：第一份 HTTP 回應；緊接首次唯讀 `OnlineRoomStore.savedGame(roomId)` 及 `OnlineRoomStore.members(roomId)`。先完成首讀，再允許房內同步或其他客戶請求。 對應隔離案例 DB-14。
- **預期輸出**：200；同房同局、youMemberId=小華、status=finished、game.result=timeout、winnerMemberId=小華；保存相同終局，小華 lastSeenAt=T+30.999999 秒。
- **必須不變**：gameId、先手、原有棋步及其重建盤面和手數與基準相同。小明的原席及 lastSeenAt=T 保持。
- **預期 Red**：回傳或首讀仍 in_progress。
- **需求依據**：FR-010、US2-4

#### BE-52 錯開期限的第二位不能在恰到期時返回

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、`savedGame`、`members`
- **意圖**：防止將第二位剛到期的原席誤當成仍可返回。
- **前置條件**：環境「期限隔離」的 HTTP 規則；Fixture「一手棋局」及「HTTP 錯開到期」。以獨立房先依 BE-50 建立等待。
- **輸入**：小華在 T+31 秒以原 Bearer 向原 roomId 送 `POST /api/online/rooms/{roomId}/sync`，沒有 request body。
- **觀測通道**：第一份 HTTP 回應；緊接首次唯讀 `OnlineRoomStore.savedGame(roomId)` 及 `OnlineRoomStore.members(roomId)`。先完成首讀，再允許房內同步或其他客戶請求。 對應隔離案例 DB-15。
- **預期輸出**：200；同房同局、youMemberId=小華、status=finished、canAct=false、game.result=void、winnerMemberId=null；首讀保存相同終局。
- **必須不變**：gameId、先手、原有棋步及其重建盤面和手數與基準相同。兩席會員、座位與 lastSeenAt 也與基準相同。
- **預期 Red**：回傳或保存 timeout、小華勝，或小華的 lastSeenAt 增至 T+31 秒。
- **需求依據**：FR-010、US2-4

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
- **觀測通道**：兩次送出回應（含回傳房間的盤面及回合）、兩個成員的 GET messages 回應，與送出前後 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：均 200；兩頁各讀到恰兩筆，以序號 1、2 排列，發訊者及暱稱依序是小明、小華，原字串逐碼位相同。
- **必須不變**：原棋步 (1,1)、棋盤、下一手（小華）及 in_progress 不變。
- **預期 Red**：兩個清單排序不同，或正好 100 個單碼位的內容被拒絕。
- **需求依據**：FR-012、FR-013、FR-015、US3-1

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
- **需求依據**：FR-013、US3-2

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
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame`、`members`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止已到期發訊者的拒絕漏存逾時勝。
- **前置條件**：環境「期限隔離」的 HTTP 規則；Fixture「保存兩則訊息的對局」，依 Fixture「HTTP 對手最近在線」建立時間。
- **輸入**：時間固定 T+30 秒，小明 呼叫 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000074","messageText":"到點"}`。
- **觀測通道**：第一份 HTTP 回應；緊接首次唯讀 `OnlineRoomStore.savedGame(roomId)` 及 `OnlineRoomStore.members(roomId)`。先完成首讀，再允許房內同步或其他客戶請求。 之後由仍具資格的小華以原 Bearer 進行 `GET /api/online/rooms/{roomId}/messages` 並讀完整有序清單；GET 只讀。
- **預期輸出**：403、code=RECONNECT_EXPIRED；首讀 timeout、勝方小華；小華 GET 200，清單恰是原兩筆。
- **必須不變**：gameId、先手、原有棋步及其重建盤面和手數與基準相同。兩席會員、座位與 lastSeenAt 也與基準相同。原第 1 筆小明「好」、第 2 筆小華的 100 個 😀、其原文、序號及作者都保持。
- **預期 Red**：小華的唯讀 GET 清單多出小明送出的「到點」，或 HTTP 回 403 且首讀 in_progress。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-45 到期時在線對手發訊

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame`、`members`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止在線對手發訊時漏存已應確定的逾時勝。
- **前置條件**：環境「期限隔離」的 HTTP 規則；Fixture「保存兩則訊息的對局」，依 Fixture「HTTP 對手最近在線」建立時間。
- **輸入**：時間固定 T+30 秒，小華 呼叫 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000075","messageText":"到點"}`。
- **觀測通道**：第一份 HTTP 回應；緊接首次唯讀 `OnlineRoomStore.savedGame(roomId)` 及 `OnlineRoomStore.members(roomId)`。先完成首讀，再允許房內同步或其他客戶請求。 之後由仍具資格的小華以原 Bearer 進行 `GET /api/online/rooms/{roomId}/messages` 並讀完整有序清單；GET 只讀。
- **預期輸出**：200；首讀 timeout、勝方小華；room.status=finished；receipt.message 與小華 GET 清單第 3 筆相等，為序號 3、小華及原文「到點」；GET 200，清單恰三筆。
- **必須不變**：gameId、先手、原有棋步及其重建盤面和手數與基準相同。兩席會員、座位與 lastSeenAt 也與基準相同。原第 1 筆小明「好」、第 2 筆小華的 100 個 😀、其原文、序號及作者都保持。
- **預期 Red**：發訊 200 且已讀到正確第 3 筆，首讀卻仍 in_progress。
- **需求依據**：FR-010、FR-016、US2-4、FR-012

#### BE-46 兩席到期的發訊

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame`、`members`
- **意圖**：防止雙席到期的送訊拒絕漏存作廢。
- **前置條件**：環境「期限隔離」的 HTTP 規則；Fixture「保存兩則訊息的對局」，兩席 lastSeenAt=T，無其他同步。
- **輸入**：時間固定 T+30 秒，小華 呼叫 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000076","messageText":"到點"}`。
- **觀測通道**：第一份 HTTP 回應；緊接首次唯讀 `OnlineRoomStore.savedGame(roomId)` 及 `OnlineRoomStore.members(roomId)`。先完成首讀，再允許房內同步或其他客戶請求。 無證據可在本前提用合資格的原席首讀訊息清單。
- **預期輸出**：403、code=RECONNECT_EXPIRED；回應不交付訊息，首讀 void、無勝方。
- **必須不變**：gameId、先手、原有棋步及其重建盤面和手數與基準相同。兩席會員、座位與 lastSeenAt 也與基準相同。
- **預期 Red**：HTTP 仍為 403，首讀仍 in_progress。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-47 另一席到期時仍在期限內的離線者發訊

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame`、`members`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止把尚可返回的離線發訊者當成已經返回而結案。
- **前置條件**：環境「期限隔離」的 HTTP 規則；Fixture「保存兩則訊息的對局」，依 Fixture「HTTP 錯開到期」建立時間。
- **輸入**：時間固定 T+30 秒，小華 呼叫 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000077","messageText":"到點"}`。
- **觀測通道**：第一份 HTTP 回應；緊接首次唯讀 `OnlineRoomStore.savedGame(roomId)` 及 `OnlineRoomStore.members(roomId)`。先完成首讀，再允許房內同步或其他客戶請求。 之後由仍具資格的小華以原 Bearer 進行 `GET /api/online/rooms/{roomId}/messages` 並讀完整有序清單；GET 只讀。
- **預期輸出**：200；首讀 in_progress、無勝方，命令回應 room.status=paused；receipt.message 與小華 GET 清單第 3 筆相等，為序號 3、小華及原文「到點」；GET 200，清單恰三筆。
- **必須不變**：gameId、先手、原有棋步及其重建盤面和手數與基準相同。兩席會員、座位與 lastSeenAt 也與基準相同。原第 1 筆小明「好」、第 2 筆小華的 100 個 😀、其原文、序號及作者都保持。
- **預期 Red**：發訊 200 且已讀到正確第 3 筆，但首次結果為 timeout、勝方小華，或其 lastSeenAt 變成 T+30 秒。
- **需求依據**：FR-010、FR-016、US2-4、FR-012

#### BE-48 到期者發訊時對手還可返回

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame`、`members`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止將過期者發訊當成提前結案的依據。
- **前置條件**：環境「期限隔離」的 HTTP 規則；Fixture「保存兩則訊息的對局」，依 Fixture「HTTP 錯開到期」建立時間。
- **輸入**：時間固定 T+30 秒，小明 呼叫 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000078","messageText":"到點"}`。
- **觀測通道**：第一份 HTTP 回應；緊接首次唯讀 `OnlineRoomStore.savedGame(roomId)` 及 `OnlineRoomStore.members(roomId)`。先完成首讀，再允許房內同步或其他客戶請求。 之後由仍具資格的小華以原 Bearer 進行 `GET /api/online/rooms/{roomId}/messages` 並讀完整有序清單；GET 只讀。
- **預期輸出**：403、code=RECONNECT_EXPIRED；首讀 in_progress、無勝方；小華 GET 200，清單恰是原兩筆。
- **必須不變**：gameId、先手、原有棋步及其重建盤面和手數與基準相同。兩席會員、座位與 lastSeenAt 也與基準相同。原第 1 筆小明「好」、第 2 筆小華的 100 個 😀、其原文、序號及作者都保持。
- **預期 Red**：發訊仍 403，卻保存 timeout，或有效席讀到原清單之外的「到點」。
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
- **需求依據**：FR-011、FR-015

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
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | DB-02、BE-03、BE-20、FE-03 |
| FR-003 | US1 | DB-03、BE-05、FE-01 |
| FR-004 | US1 | BE-07、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-04、BE-07、BE-10、BE-11、BE-12、BE-13、BE-14、FE-01、DB-07、DB-08、DB-09、BE-23 |
| FR-006 | US1、US2 | BE-16、BE-17、BE-18、FE-01、BE-37 |
| FR-007 | US1 | BE-19、BE-20、FE-03 |
| FR-008 | US2 | DB-19、BE-28、BE-32、BE-37、FE-08 |
| FR-009 | US2 | DB-05、BE-31、FE-07 |
| FR-010 | US2、US3 | DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-33、BE-34、BE-36、BE-50、BE-51、BE-52、FE-07、FE-09、BE-43、BE-44、BE-45、BE-46、BE-47、BE-48 |
| FR-011 | US1、US2、US3 | BE-06、DB-06、BE-33、BE-34、BE-35、FE-07、BE-49 |
| FR-012 | US3 | BE-38、BE-42、BE-43、BE-45、BE-47、FE-10 |
| FR-013 | US3 | BE-38、BE-39、BE-40、BE-41、FE-10、FE-12 |
| FR-014 | US3 | FE-11 |
| FR-015 | US1、US2、US3 | DB-01、DB-03、DB-04、DB-06、BE-32、BE-33、BE-34、FE-07、BE-38、BE-42、BE-49、FE-10 |
| FR-016 | US1、US2、US3 | DB-01、DB-02、DB-03、DB-04、BE-02、BE-04、BE-05、BE-06、BE-08、BE-09、BE-15、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-32、BE-34、BE-35、BE-37、BE-41、BE-42、BE-44、BE-45、BE-46、BE-47、BE-48 |
| FR-017 | US1 | FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-06 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-06 |
| SC-003 | US1 | DB-04、BE-08 |
| SC-004 | US3 | FE-10 |
| SC-005 | US3 | FE-10 |
| US1-1 | US1 | BE-01、BE-02、FE-01 |
| US1-2 | US1 | BE-03、BE-20、FE-03 |
| US1-3 | US1 | BE-05、FE-01 |
| US1-4 | US1 | BE-07、FE-01、FE-02、FE-06 |
| US1-5 | US1 | BE-10、BE-11、BE-12、BE-13、BE-14 |
| US1-6 | US1 | BE-16、BE-17、BE-18、FE-01 |
| US1-7 | US1 | BE-19、BE-20 |
| US1-8 | US1 | FE-04、FE-05 |
| US2-1 | US2 | BE-32、FE-08 |
| US2-2 | US2 | DB-05、BE-31、FE-07 |
| US2-3 | US2 | DB-06、BE-33、BE-35、FE-07 |
| US2-4 | US2、US3 | DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-34、BE-50、BE-51、BE-52、FE-07、FE-09、BE-44、BE-45、BE-46、BE-47、BE-48 |
| US3-1 | US3 | BE-38、FE-10 |
| US3-2 | US3 | BE-39、BE-40、BE-41、FE-10、FE-12 |
| US3-3 | US3 | FE-11 |

- FR-017、FR-018、NFR-001、SC-001、SC-002 由瀏覽器量度指定模式或可見狀態，後端回應無法斷言畫面內容及延遲。
- FR-016、SC-003 的交易競合由後端驗證，瀏覽器按鈕及傳輸時機不足以穩定安排同操作併發。FR-005 的無效手由後端斷言，畫面已阻止無資格送出。
- FR-013 的輸入回饋由畫面驗證，房外鑑權由 HTTP 驗證。FR-014 的渲染由瀏覽器驗證，HTTP 文字回應不足以確認其畫面呈現。

## 風險與未涵蓋

- 只用參考宣告及規劃文件描述待建能力，應用接線、排程實際啟用及效能需待實作執行。格式查核只驗文件。
- FE-06 驗證指定本機條件及一次確認，規格未定義統計比例。外部網路延遲及抽籤分布沒有門檻。
- FR-017 驗證兩個既有模式的入口、基本輪替及電腦回合。既有人機策略細節的樣本和判準未隨規劃提供。
- HTTP 錯誤只比對合約已列的狀態與代碼及提示存在。除 UI 計畫給定的文字，合約沒有固定 message 原文。
- 隔離環境缺少可實證的儲存部分失敗注入點及指定故障時點；交易回滾的故障情境未涵蓋。兩個併發請求不主張固定鎖取得順序。

- BE-21～30、BE-50～52、BE-44～48 在真 HTTP 下測路由、原身分、回應或可見結果及緊接讀到的保存結果。從前提完成到第一次有效唯讀之間，其他原席的同步會評估期限且可能續期，其他合法落子、離開或發訊也可能觸發評估或改寫狀態。方案排除這些客戶寫入；online 定時評估仍可能在命令前或回應後補上同一保存結果。業務時鐘固定與存取 SELECT 無法排除這個寫入者。隔離案例對照見上列 Seams 與各案例，只主張能觀測的效果。
- BE-44～48 缺同效、可隔離的送訊公開命令，HTTP 缺可靠排程控制或能獨立判定寫入者、提交相對回應順序的證據。BE-44～46 首讀成功無法證明發訊命令自行在回應前提交 timeout／void；BE-47 可驗回應為 paused 與實際新增訊息，BE-48 可驗拒絕及清單不變。BE-46 無可確認具資格的原席或公開訊息讀取邊界，完整清單未受斷言。
- BE-24、29、30、47、48、50 與相應 Store 案中，`savedGame` 的 in_progress 與無勝方不能區分已持久保存 paused 和仍保存 playing。命令或同步回傳的狀態可直接驗其可見結果；缺少可獨立唯讀的已提交房間狀態或同效證據。用 sync 再讀會再次評估，不能追溯首次保存。兩席已到期時亦無獨立公開命令可讀出逾期前後完整房狀態以判別其第一次保存。
- BE-26、28、32 與對照 Store 案用 members 首讀驗證移除有效席；已移除者的歷史 lastSeenAt 無公開唯讀查詢。尚在房的另一席時間與棋局不變須驗證。離房回應的固定 room=null 按已明定的重送情境斷言。
- Store 的定時案例以明列的單次 assessRooms 取得首次保存結果。實際 Spring 排程已啟用、時鐘接線及不同寫入者取得房鎖的順序仍缺可執行證據。FE-07／09 保留使用者看到的等待、續局及終局。
