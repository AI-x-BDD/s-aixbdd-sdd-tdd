# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：[產品規格](project/specs/001-connect-four-online/spec.md)、[介面盤點](project/specs/001-connect-four-online/plan.md)、[技術研究](project/specs/001-connect-four-online/research.md) §2–4、[技術堆疊](project/specs/001-connect-four-online/techstack.md)、[HTTP 合約](project/specs/001-connect-four-online/contracts/openapi.yaml)、[資料模型](project/specs/001-connect-four-online/data/data-model.dbml)、[畫面規劃](project/specs/001-connect-four-online/ui/plan.md) §2–5。沒有獨立通知端點。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管、歷史對局清單，均屬 spec 的 Out of Scope。

## 開發順序

User Story 先依彼此的依賴排序，無依賴時沿用 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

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
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §3 O2、§4–5 | US1 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3 O3、§4–5 | US2 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3 O4、§4–5 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | openapi.yaml createRoom、joinRoom、markReady | US1、US2 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | openapi.yaml playMove、GameSnapshot、Receipt | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | openapi.yaml syncRoom、leaveRoom、info.description | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | openapi.yaml sendMessage、listMessages、Message | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data-model.dbml d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data-model.dbml d2_game | US1、US2 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data-model.dbml d3_presence | US2 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data-model.dbml d4_messages | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL 8.4；公開資料邊界與真 HTTP 整合 | `mvn -f connect-four/backend/pom.xml verify` |
| 瀏覽器 | F1、F2、F3、F4 | Playwright Chromium，獨立兩頁接 Vite 與後端，端到端 | `npm --prefix connect-four/frontend run test:e2e` |

HTTP 合約決定網路欄位與錯誤碼；資料模型決定保存的業務狀態；參考宣告提供可呼叫邊界的能力證據。技術研究列為待實作驗證，下列待建 seam 最早在首個使用它的驗證案例開始時可用，實際接線及交易效果待實作驗證。

## Seams

| seam | 介面 | 能抓到 | 抓不到 |
| ---- | ---- | ---- | ---- |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1 | 房碼、有效席位、準備、授權、重送及同局開啟 | 雙頁畫面更新、排程時序 |
| `POST /api/online/rooms/{roomId}/moves` | B2 | 合約驗證、身份回合、盤面結果、一手至多一次 | 在排程爭用下，僅憑 HTTP 終態無法識別哪個寫入者裁定 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3 | 真實憑證與路由，原席位續局、離開及終局 | 同步本身可能寫入，不能作為他項操作的唯讀取證 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | 授權、字數、保存順序、房外隔離及訊息重送 | POST 與排程競合的首次裁定歸因；GET 無法觀察棋步與在線時間 |
| `OnlineRoomStore.registerRoom`、`joinRoom`、`ready`、`members` | D1 | 真 MySQL 的同一收據與單一空席、成員資料保存 | HTTP 認證及實際路由 |
| `OnlineRoomStore.play`、`leave`、`sync`、`assessRooms` | B2、B3、D2、D3 | 在僅啟動資料庫的環境驗證指定公開命令及提交結果，含原時間和唯一終局 | Bearer 到會員的轉接、HTTP 狀態碼及實際排程接線 |
| `OnlineRoomStore.savedGame`、`moves`、`members` | D1、D2、D3 | 只讀已提交棋步、結果、席位和時間（research.md §3 的 SELECT 摘錄） | 無公開唯讀已保存房間狀態字串或房內訊息；讀取不會執行目標業務命令 |
| O1、O2、O5 菜單、入房、棋盤及回合路徑 | F1、F2 | 雙頁操作、重排回應、可見結果、兩既有模式與配色 | 私有資料、鎖競爭執行順序 |
| O3 斷線、原頁返回與離房 | F3 | 續局及終局顯示、兩頁鎖盤 | 縮小到命令交易的寫入歸因 |
| O4 原席聊天及送出操作 | F4 | 兩頁作者與純文字、回饋及訊息顯示 | 交易回滾與期限裁定寫入者 |

### 期限情境的公開邊界比較

依 research.md §3–4、參考的 `OnlineRoomService`、`OnlineRoomStore`、`OnlineRoom`、`OnlinePresenceScheduler`、測試環境與 OpenAPI。各列適用自己的角色、時間與結果。資料層組以真庫中原席摘要維持會員前提，由公開命令單獨執行並首讀已提交狀態。HTTP 組保留原 Bearer、路由、應答與可見效果。Store 宣告未證明交易、授權映射與拒絕型別的實際行為，這些是待驗證能力。

| 受保護情境及案例 | 逐一比較公開候選與取證 |
| --- | --- |
| 落子時裁定。過期當前玩家且對手在線 BE-21；在線當前玩家且對手過期 BE-22；兩席過期 BE-23；雙方未過期且離線 BE-24；滿 5 秒但尚無同步先寫暫停 DB-12；過期當前玩家且對手仍可返回 BE-30；對手已過期且當前玩家尚可返回 BE-38。 | HTTP moves 保留原合法輪次及拒絕碼。服務 `play` 接門面憑證，但沒有獨立建立或停排程的證據。DB-07 選 `Store.play`，用同一角色摘要、正確棋局／手數／可用欄和原時間，分別首讀錯誤後仍須提交的 timeout／void，及等待時不增手、不續期。領域 `play`／`evaluate` 可驗盤和時間推導，沒有會員交易，無法替代。DB-12 比較 5 秒前後的合法手，前提沒有同步或排程預先暫停。等待的保存狀態字串沒有唯讀通道。 |
| 離房時裁定。過期者、對手在線 BE-25；在線者、對手過期 BE-26；雙方過期 BE-27；未到期離線者主動離開 BE-28；過期者、對手仍可返回 BE-29。 | HTTP leave 驗真實身分與結果。服務 `leave` 沒有獨立控制證據。DB-08 選 `Store.leave`，以原席摘要及同時間逐組檢查 timeout／void 與釋位資格。BE-28 離開要有 resignation，排程只能留下等待，原首次保存讀已足以區分。BE-32 固定 T 的認輸同理。領域 `resign`／`evaluate` 不具交易與原席釋位的組合效果。BE-29／DB-08 首讀只證明仍無勝負、沒有更動席位及期限。 |
| 同步時裁定。5 秒兩側 DB-05、BE-31；到期前原席重連 DB-06、BE-33；到期當刻的過期者／在線者／雙方過期／仍等待 DB-09、BE-39；仍可返回者同步勝出 DB-10、BE-40；已終局的過期同步 BE-34。 | HTTP sync 與服務 `sync` 均會讀寫，可能替其他命令完成判定。DB-05／06 的直接 `Store.sync` 已隔離各自情境。DB-09／10 選同一 Store 入口驗到期及返回的不同角色和時序。領域 `checkIn`／`evaluate` 無原摘要授權和持久更新。BE-34 覆蓋已裁定後的終局穩定，BE-33 與 FE-08、FE-10 分別保留重啟與可見流程。 |
| 定時評估。先到期且對手在線、同時到期、一席先到期而另一席仍離線可返回及下一秒再到期 DB-11。 | 參考排程在 online profile 約每秒呼叫服務 `assessRooms`，沒有可證明排程實際執行次序或停用的控制。DB-11 以 `Store.assessRooms` 單獨執行定時評估對未裁定房間的已知寫入效果。同步能有相同終局，卻多了原席認證與續期效果。領域 `evaluate`／`finish` 沒有交易，不能證明保存。 |
| 發訊時裁定。發訊者過期、對手在線 BE-49；在線對手發訊 BE-50；雙方過期 BE-51；仍可返回的離線者發訊 BE-52；發訊者過期、對手仍可返回 BE-53。 | POST messages 是唯一有證據能同時驗原席發訊授權、訊息／收據與期限效果的入口。參考服務與 Store 沒有公開發訊命令；領域操作、同步及定時評估均不能寫同一筆訊息和收據。GET messages 只供有資格的原席讀清單，依 listMessages 不更新棋局或在線。保持整合觀察，期限裁定寫入者未能隔離。 |
| 終局穩定與競爭 BE-16、BE-32、BE-34、BE-37、BE-54。 | 棋步、離房、同步和定時評估都有機會碰到終局。BE-37 的合法終手、同角色離開與固定 T 讓排程無到期效果，原兩回應和首讀驗共同結果，不主張鎖先後。BE-32、BE-34、BE-54 的既有首讀與固定前提分別保留重送、過期返回與重啟。 |

每組從建立前提到首讀都排除其他玩家、頁面輪詢及後續寫入操作。B2 moves、B3 leave/sync、B4 POST messages 與定時評估在期限上都可能改寫結果，HTTP 啟動後仍有排程競合。獨立資料庫組只執行指定命令，另用連線呼叫 `savedGame`、`moves`、`members` 的 SELECT 路徑取證。B1 的 create/join/ready 無對局期限裁定合約，既有房准入或準備拒絕不能替代上述任一操作。低階 `createGame`／`addMove` 只建立或寫棋步，無相同裁定、會員與收據效果。前端 O2～O4 透過相應 HTTP 操作並保留使用者旅程，無獨立寫入者證據。

期限語意依 FR-009、FR-010、OpenAPI 全域 §info.description 及各命令說明：5 秒暫離、30 秒到期，等於門檻已生效；落子拒絕只約束棋步，應有的等待或裁定仍須在相關請求回覆前完成。僅同步續期。對於同時到期，已確認勝負不再改寫。

## 測試資料與環境

### 環境

- **資料庫**：每一案例及獨立試驗資料列用新的 Testcontainers MySQL 8.4 測試庫狀態，先套用遷移；案例結束清理容器。重啟案例在同一案例內保留原測試庫。可使公開 Store 透過其 Connections 接上同一測試庫；只有真 HTTP/畫面案例啟動應用。依 research.md §3–4。
- **獨立資料存取**：依 research.md §3–4 與參考 Store 建構子，測試環境可只啟動 MySQL，透過公開連線來源建立獨立 Store，再套用規劃中的遷移。這一組不啟動 HTTP 應用及其 online 排程；前置命令完成後，依案例明定時點執行唯一目標操作。命令完成（含拒絕或例外）後，使用公開 Store 的唯讀方法另讀已提交狀態。HTTP 組使用同庫首讀，排程仍可在期間寫入。
- **時鐘**：T=2026-12-13T00:00:00Z，UTC；最後在線以微秒精度比較，5 與 30 秒均含等於。每次推進前完成前置命令；Store 只執行指定業務命令以隔離，HTTP 僅排除其他客戶端，不能假定可暫停排程。單次延遲測試以同一單調時間軸衡量，兩頁在前景且本機無額外網路延遲。
- **先手**：一般固定小明（資料層索引 0），對照 case BE-05 另指定小華。分頁憑證、房碼及 HTTP 會員／房間／棋局識別從建立結果或該原分頁取得。房碼樣例用於不存在資料，不代替實際產生值。
- **身分與參數**：小明、小華、小美各用各自原 Bearer。JSON 的 {roomId} 取房間回應；{code} 與 {gameId} 分別取建房及開局回應，代入後才送出。資料層不足以測真實憑證解析，Store 使用分別綁在三個合法測試身分上的確定摘要（32 bytes，分別全 0x11、0x22、0x33）。資料層已知 UUID 尾碼用 101（房 A）、102（小明）、103（小華）、104（小美），其餘位元同 O1 格式。On 為 UUID `00000000-0000-4000-8000-` 接 12 位十進位 n；Hn 為本案例不變的 32 bytes（每 byte 用 n），重送沿用原摘要。
- **瀏覽器**：Playwright Chromium 的兩位房客及房外訪客各用獨立情境；前端測試埠 5194，後端 8194（research.md §2、§4）。舊盤案例留存公開的 HTTP 回應，再以明確的送達順序控制前端的首次觀測。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 資料層單席 | ROOM01；小明紅方 | `registerRoom(房 A, ROOM01, 小明的 ID, 小明, 小明摘要, O1, H1, T)` | US1 DB-01 之後 |
| 資料層雙席 | 同房小明及小華 | 資料層單席後呼叫 `joinRoom(ROOM01, 小華的 ID, 小華, 小華摘要, O2, H2, T)` | US1 DB-02 之後 |
| 資料層空盤 | 小明先手，空棋盤 | 資料層雙席後依序 `ready(房 A, 小明摘要, O4, H4, T, 先手索引 0)`、`ready(房 A, 小華摘要, O5, H5, T, 先手索引 0)`，取首次開局的 gameId | US1 DB-03 之後 |
| 資料層一手棋局 | 第 1 欄底列紅棋，小華下一手 | 資料層空盤後 `play(房 A, 小明摘要, O7, H7, gameId, 1, 1, T)` | US1 DB-04 之後 |
| 資料層二手棋局 | 第 1 欄底紅、第 2 欄底黃，小明第 3 手 | 資料層一手棋局後 `play(房 A, 小華摘要, O8, H8, gameId, 2, 2, T)` | US1 DB-04 之後 |
| 單席等候 | 小明紅方、原房碼 | 小明在 T 向 POST /api/online/rooms 送 O1 與 nickname=小明 | US1 BE-01 之後 |
| 雙席等候 | 小明與小華原席、未準備 | 單席等候後，小華以 O2、nickname=小華、原 code 送 POST /api/online/rooms/join | US1 BE-02 之後 |
| 空盤棋局 | 原房、42 空格，小明先手 | 雙席等候後，在 T 先由小明持 O4、再由小華持 O5 向 POST /api/online/rooms/{roomId}/ready 準備 | US1 BE-05 之後 |
| 房主已準備的雙席 | 小明準備，小華未準備 | 雙席等候後在 T 只由小明向 POST /api/online/rooms/{roomId}/ready 送 O4 | US1 BE-05 之後 |
| 一手棋局 | 第 1 欄底列紅，小華應走第 2 手 | 空盤棋局後，小明透過 POST /api/online/rooms/{roomId}/moves 以 O10、原 gameId、turnNumber=1、columnNumber=1 走棋 | US1 BE-07 之後 |
| 二手棋局 | 欄 1、2 底各紅黃 1 顆，小明走第 3 手 | 一手棋局後，小華用 O101、原 gameId、turnNumber=2、columnNumber=2 送 POST /api/online/rooms/{roomId}/moves | US1 BE-07 之後 |
| 六手滿欄 | 第 3 欄紅黃交替填滿，無勝負 | 空盤棋局後依次在 POST /api/online/rooms/{roomId}/moves 走欄 3 共 6 手；使用 O101 至 O106、原 gameId 及對應手數 | US1 BE-07 之後 |
| 紅方直連四前六手 | 欄 1、2 各 3 顆、無勝負 | 空盤棋局後在 POST /api/online/rooms/{roomId}/moves 依序送 1,2,1,2,1,2，O101 至 O106、原 gameId 及對應手數 | US1 BE-07 之後 |
| 七手紅方勝局 | 欄 1 底起 4 紅，欄 2 底起 3 黃 | 紅方直連四前六手後，小明向 POST /api/online/rooms/{roomId}/moves 以 O107、原 gameId、turnNumber=7、columnNumber=1 終局 | US1 BE-15 之後 |
| 獨立雙頁 | 小明與小華各開一個前景頁，起始為模式選單 | 以兩個獨立情境開啟四子棋首頁，必要時再給小美獨立頁 | US1 FE-01 前的環境 |
| 雙頁一手棋局 | 兩頁同房及 1 手，第 1 欄底紅 | 獨立雙頁按「線上雙人」；小明填暱稱並按「建立房間」；小華填暱稱與原房碼按「加入房間」；雙方按「準備」，小明按第 1 欄 | US1 FE-01 之後 |
| 保存兩則訊息的對局 | 1 手棋與兩筆已確認訊息 | 一手棋局後在 T 由小明、小華依序向 POST /api/online/rooms/{roomId}/messages 送 O80、messageText=好 和 O81、messageText=等我 | US3 BE-41 之後 |

- 盤面自頂列到最底列；落點列自底向上。案例寫「保存 (手,欄)」時以 moves 中 turn 間隔 1、欄對應序列比較；盤色依先手及已保存的序列演算。勝局路徑第 7 手是第 1 欄底起第 4 顆紅棋。
- **期限試驗資料**：資料層用資料層一手或二手棋局。HTTP 用同手數的 HTTP Fixture，聊天用「保存兩則訊息的對局」。兩席皆從 T 起算。需要小華最近在線時只由小華在 T+29 秒同步一次，需要錯開到期時只由小華在 T+1 秒同步一次。每次完成前置操作才推進時鐘。所有試驗資料組使用獨立房，目標操作前不送其他可寫入的請求；各案例指明實際角色。Store 的前置同步從 US2 DB-05 之後可用，原席 HTTP 同步以 US2 BE-31 驗證之際及後續續局案例確認；較早案例中由同案先以回應／成員首讀驗證前置續期。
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
- 「恰」表示只有所列成員或紀錄，未指定順序則按識別配對；訊息及棋步依序號有序。空、null 與無值按所屬合約區分；「不含」表示檢查公開回應全體。「已保存／首讀」指命令結束後由另一連線讀取的公開資料，回應快照不能替代。
- 「有可讀原因」表示存在面向使用者的錯誤說明，固定字串只用 UI 已定字樣。「鎖定」表示全部可落子控制不可用。≤2 秒包含等於。併發合法結果集合只接受逐案列明的組合。

### US1 與朋友從建房玩到終局

#### DB-01 保存單席與原建房收據

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.registerRoom`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止重送建房配置第二個席位
- **前置條件**：環境「資料庫」及「時鐘」
- **輸入**：在 T 以房 A、ROOM01、小明的 ID、暱稱小明、小明摘要、O1、H1 呼叫 registerRoom 兩次，第二次改用候選房 ID 小美的 ID；其他輸入一致。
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
- **輸入**：T 併發 `joinRoom(ROOM01, 小華的 ID, 小華, 小華摘要, O2, H2, T)` 和 `joinRoom(ROOM01, 小美的 ID, 小美, 小美摘要, O3, H3, T)`。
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
- **輸入**：T 先以小明摘要、O4、H4 準備房 A，再用小華摘要、O5、H5 準備；其後重送小華 O5/H5，另送小華 O6/H6；每次先手索引 0。
- **觀測通道**：ready 公開回傳及 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：小明首次 ready 沒有棋局。小華首次、重送及再次準備的遊戲識別均相等，公開首讀為該唯一 gameId、firstMemberId=小明、moves 空、result=in_progress、winner 空。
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
- **觀測通道**：命令回應、緊接的 `OnlineRoomStore.savedGame(roomId)` 和 `OnlineRoomStore.members(roomId)`，以已提交棋步重建盤面。
- **預期輸出**：200；receipt.move 為 (手1,欄1,底列1,紅)，room.game.moveCount=1、currentMemberId=小華、turnNumber=2，棋盤只有底列第 1 欄紅棋。保存恰有 (1,1)。
- **必須不變**：result=in_progress、winnerMemberId=null、原 gameId 與兩原會員識別及席位均等於輸入前。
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

#### BE-09 重用操作識別時拒絕更改輸入、目標或動作

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止另一個輸入劫用首次操作收據
- **前置條件**：Fixture「一手棋局」，小明已用 O10 走第 1 手。每組獨立重建。跨目標組另在小明同一原憑證下建立另一房，用不同的建房、入房與準備 ID 開局，該房輪到小明第 1 手。
- **輸入**：小明持同一憑證及 O10，三組分別向原房 moves 送原 gameId、turnNumber=1、columnNumber=2；向另一房 moves 送其 gameId、turnNumber=1、columnNumber=1；向原房 leave 送僅含 O10 的操作。
- **觀測通道**：命令回應、所涉房間緊接的 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：各組都為 409、code=OPERATION_CONFLICT。
- **必須不變**：兩房各自的原席、棋步序列、先手、結果及勝方等於送出前。
- **預期 Red**：跨房或跨動作將 O10 視為新操作，另一房保存第 1 手或原房變成 resignation。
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

#### BE-14 房外行棋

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

#### BE-15 任一方向連四判勝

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

#### BE-16 終局後落子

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
- **輸入**：小明呼叫 leave，body 為 O21；先讀 members，再由小美以 O22、nickname=小美 及舊房碼加入。
- **觀測通道**：HTTP 回應及首次離開後 `OnlineRoomStore.members(roomId)`
- **預期輸出**：離開 200、members 為空，小美 404、code=ROOM_NOT_FOUND。
- **必須不變**：無。現有席位在離開時釋出，房碼應失效，沒有要求保持且可從本案通道驗證的狀態。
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
- **前置條件**：Fixture「雙頁一手棋局」。保留同房空盤回應和確認後的 1 手回應。
- **輸入**：在確認同房 1 手回應後交付同房 0 手低 revision 回應，下一個同步回應先不交付。
- **觀測通道**：受測頁面在每次交付後、下一次同步前的盤面、手數、回合與欄可用狀態。
- **預期輸出**：仍顯示 1 手、第 1 欄底紅棋；小華有權落子，小明欄位停用。
- **必須不變**：盤面、手數及目前回合等於晚到回應前。
- **預期 Red**：盤面變空或又輪到小明。
- **需求依據**：FR-004、US1-4

#### FE-03 較高版本的別房快照無法換房

- **類型**：TDD Slice
- **介面／seam**：F2／對局同步畫面
- **意圖**：防止前端用別房的較高版本覆蓋目前棋局
- **前置條件**：Fixture「雙頁一手棋局」；另開獨立房並走 1,2,1,2,1,2，等待拿到該房 revision 大於受測房的回應，受測房仍保持 1 手。若公開版本值不足以形成此前提，需可安排交付的合約快照。
- **輸入**：將另一房 6 手的同步快照送達受測頁，先不交付下一份正常同步。
- **觀測通道**：該頁首次處理回應後的房碼、席位、盤面、手數與回合。
- **預期輸出**：原房、1 手、底列第 1 欄紅棋、輪到小華。
- **必須不變**：房碼、原席、全盤及行棋人等於送達前。
- **預期 Red**：畫面視為新狀態而出現別房的 6 手。
- **需求依據**：FR-004、US1-4

#### FE-04 拒絕原因在加入表單可讀

- **類型**：TDD Slice
- **介面／seam**：F1／O1
- **意圖**：防止入房遭拒後沒有可理解原因
- **前置條件**：Fixture「獨立雙頁」；分別準備已關房、無此房的房碼及雙席等候房。
- **輸入**：小美選「線上雙人」，暱稱填小美，依次在獨立前提中填入已關閉房碼、確認不與已建房碼相同的格式合法房碼 ZZZ999、以及滿房房碼，再按「加入房間」。
- **觀測通道**：加入區下方錯誤文字及原住客的座位顯示。
- **預期輸出**：關房與不存在房碼都顯示「找不到房間，或房碼已失效」；雙席房顯示「房間已滿」。
- **必須不變**：雙席房的原兩位房客座位保持。
- **預期 Red**：第三個頁面顯示房內席位或沒有對應錯誤文字。
- **需求依據**：FR-002、FR-007、US1-2

#### FE-05 既有模式均可對戰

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

#### FE-06 線上桌遊配色及字體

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

#### FE-07 對手 2 秒內看見確認棋步

- **類型**：TDD Slice
- **介面／seam**：F2、B3／O2 及週期同步
- **意圖**：防止已確認棋步超過 2 秒才出現在對手頁
- **前置條件**：環境「瀏覽器」；依 Fixture「雙頁一手棋局」建房及準備，停在 0 手、兩頁均見小明先手，前景連線且無額外網路延遲。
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
- **輸入**：小華以原摘要呼叫 `sync(房 A, 小華摘要, Clock)`；獨立房的 Clock 分別固定 T+4.999999 秒與 T+5 秒。
- **觀測通道**：sync 的 Membership.room.status；回傳後首讀 `OnlineRoomStore.members(roomId)` 和 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：4.999999 秒為 playing；5 秒為 paused。小華 lastSeenAt 等於呼叫時刻。
- **必須不變**：小明 lastSeenAt=T，保存棋步為 (1,1)。
- **預期 Red**：5 秒仍為 playing。
- **需求依據**：FR-009、US2-2

#### DB-06 未到期本人同步可續原席

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止重連期限前拒絕原玩家續局
- **前置條件**：Fixture「資料層一手棋局」；先讓小華於 T+28 秒持原摘要同步完成，再以 members 確認小華 lastSeenAt=T+28 秒、小明仍為 T。
- **輸入**：小明持原摘要呼叫 `sync(房 A, 小明摘要, Clock)`，Clock 固定 T+29.999999 秒。
- **觀測通道**：回傳 Membership.room、memberId，隨即 `OnlineRoomStore.members(roomId)` 與 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：playing；memberId 仍是小明，lastSeenAt 更新為 T+29.999999 秒。
- **必須不變**：小華 lastSeenAt=T+28 秒；棋局 ID、(1,1)、先手及 in_progress 保持。
- **預期 Red**：T+29.999999 秒已遭當作過期而不能續局。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### DB-07 落子自己完成期限裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止落子拒絕後漏存應有的期限裁定
- **前置條件**：環境「獨立資料存取」及「時鐘」。分組用資料層一手棋局（小華下一手）或二手棋局（小明下一手）。小明最後在線一律 T；小華按下列時間只做一次前置同步，完成後確認兩席時間及 in_progress。
- **輸入**：每組呼叫 `play(房 A, 原席摘要, O60, H60, 原 gameId, 手數, 3, now)` 一次。①二手局小明、第 3 手、小華最後在線 T+29 秒、now=T+30。②一手局小華、第 2 手、小華最後在線 T+29 秒、now=T+30。③一手局小華、第 2 手、小華最後在線 T、now=T+30。④一手局小華、第 2 手、小華最後在線 T+1、now=T+29。⑤一手局小華、第 2 手、小華最後在線 T+1、now=T+30。⑥二手局小明、第 3 手、小華最後在線 T+1、now=T+30。
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)` 的 result、winner、gameId、先手與棋步，以及 `OnlineRoomStore.members(roomId)` 的有效席位及 lastSeenAt。命令返回或拒絕後立刻唯讀，期間無排程、其他命令或同步。
- **預期輸出**：各組落子均無確認棋步。①②首讀 timeout、勝方小華；③首讀 void、勝方為空；④⑤⑥首讀 in_progress、勝方為空。HTTP 的拒絕碼由 BE-21～24、BE-30 及 BE-38 驗證。
- **必須不變**：原 gameId、先手、棋步與兩席最後在線值保持；不會用重送或同步補寫。
- **預期 Red**：①收到拒絕後首讀 in_progress，或③未提交 void。⑤若把非同步當返回，首讀會錯成 timeout、小華勝。
- **需求依據**：FR-009、FR-010、FR-015、US2-2、US2-4

#### DB-08 離房自己完成期限裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止離房在需要裁定時只處理席位
- **前置條件**：環境「獨立資料存取」及「時鐘」；各組用資料層一手棋局，小明最後在線 T，小華最後在線按下列資料，目標前先唯讀確認 in_progress。
- **輸入**：於 Clock=T+30 秒，以原席摘要呼叫 `leave(房 A, 原席摘要, O65, H65, Clock)`。①過期小明，小華 T+29。②在線小華，小華 T+29。③過期小華，小華 T。④過期小明，小華 T+1。
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)` 的 result、winner、gameId、先手與棋步，以及 `OnlineRoomStore.members(roomId)` 的有效席位及 lastSeenAt。命令返回或拒絕後立刻唯讀，期間無排程、其他命令或同步。
- **預期輸出**：①首讀 timeout、勝方小華，兩席保留；②首讀同為 timeout、小華勝、小華有效席位已釋出；③首讀 void、勝方空，兩席保留；④首讀 in_progress、勝方空，兩席保留。結案的 HTTP 狀態、收據與身分由 BE-25～27、29 驗證。
- **必須不變**：各組棋局識別、棋步、先手及仍可讀的有效席位 lastSeenAt 均等於各自基準。
- **預期 Red**：②小華離房但首讀 in_progress，或①③拒絕後首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-09 同步自己完成到期裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止同步只回傳時間推算而漏存該次裁定
- **前置條件**：環境「獨立資料存取」及「時鐘」；各組用資料層一手棋局，小明最後在線 T，小華最後在線按下列資料。推進前確認 in_progress，沒有其他同步。
- **輸入**：於 Clock=T+30 秒，各獨立房只呼叫一次 `sync(房 A, 原席摘要, Clock)`。①小明，小華最後在線 T+29。②小華，小華最後在線 T+29。③小華，小華最後在線 T。④小明，小華最後在線 T+1。
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)` 的 result、winner、gameId、先手與棋步，以及 `OnlineRoomStore.members(roomId)` 的有效席位及 lastSeenAt。命令返回或拒絕後立刻唯讀，期間無排程、其他命令或同步。
- **預期輸出**：①②首讀 timeout、勝方小華；③首讀 void、無勝方；④首讀 in_progress、無勝方。小明始終為 T；小華①保留 T+29、②更新為 T+30、③保留 T、④保留 T+1。HTTP 的等待快照及過期身分資格由 BE-39 驗證。
- **必須不變**：兩席身分、棋局識別、先手與棋步維持。
- **預期 Red**：①或③即使回傳當前裁定，首讀仍為 in_progress；③或④過期者 lastSeenAt 被改成 T+30。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-10 仍有期限的離線者返回即勝出

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止可返回的原席位同步成功卻沒有完成逾時勝
- **前置條件**：環境「獨立資料存取」與 Fixture「資料層一手棋局」。T+1 秒小華以原摘要同步；T+30 秒小明先同步，首讀確認 in_progress、小明仍 T、小華仍 T+1。
- **輸入**：在同一 T+30 秒，小華以原摘要呼叫 `sync(房 A, 小華摘要, Clock)`，確定前次同步已結束才開始。
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)` 的 result、winner、gameId、先手與棋步，以及 `OnlineRoomStore.members(roomId)` 的有效席位及 lastSeenAt。命令返回或拒絕後立刻唯讀，期間無排程、其他命令或同步。
- **預期輸出**：首讀為 timeout，勝方小華；小華 lastSeenAt=T+30。
- **必須不變**：小明仍為 T，兩原席、原局、先手及 (1,1) 保持。
- **預期 Red**：小華 lastSeenAt 已更新，首讀仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-11 定時評估獨立提交逾時結果

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.assessRooms`、`savedGame`、`members`
- **意圖**：防止定時評估漏掉待裁定棋局而靠之後的同步補寫
- **前置條件**：環境「獨立資料存取」及「時鐘」；各組為資料層一手棋局。小明最後在線 T；小華①於 T+29 同步，②最後在線 T，③於 T+1 同步。確認 in_progress 且只有指定資料層操作。
- **輸入**：三組都在 Clock=T+30 秒呼叫 `assessRooms(Clock)` 一次。③完成第一個首讀後才將時間推到 T+31，再單獨評估一次。
- **觀測通道**：每次評估返回後、下一次評估之前，分別首讀 `OnlineRoomStore.savedGame(roomId)` 及 `members(roomId)`。
- **預期輸出**：①T+30 timeout、小華勝；②T+30 void、無勝方；③T+30 保持 in_progress、無勝方，T+31 變為 void、無勝方。
- **必須不變**：兩原席時間、識別、棋局 ID、先手及 (1,1) 保持。
- **預期 Red**：①或②首讀仍 in_progress；③於 T+30 提早判勝，或 T+31 仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-12 對手達 5 秒當刻的落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止落子靠先前同步寫入 paused 才會拒絕
- **前置條件**：環境「獨立資料存取」及「時鐘」。兩組用資料層一手棋局，只讓當前玩家小華於 T+1 秒同步，先確認小明仍 T、小華為 T+1，棋局仍一手且 in_progress。
- **輸入**：各組只呼叫一次 `play(房 A, 小華摘要, O60, H60, 原 gameId, 2, 3, now)`，時間分別為 T+4.999999 秒與 T+5 秒。
- **觀測通道**：命令回傳或拒絕後立即另讀 `OnlineRoomStore.savedGame(roomId)`、`members(roomId)`，期間無同步或定時評估。
- **預期輸出**：前一組確認第 2 手，首讀恰為 (1,1)、(2,3)；達 5 秒的組拒絕，首讀仍恰為 (1,1)。
- **必須不變**：原局識別、原席、先手、時間及 in_progress 相同。
- **預期 Red**：沒有預先同步時，T+5 仍接受第 2 手。
- **需求依據**：FR-009、FR-010、US2-2

#### BE-21 過期當前玩家落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 過期當前玩家落子 時未依原期限處理
- **前置條件**：環境「時鐘」與Fixture「二手棋局」；T 時已確認全部棋步，小明最後在線為 T，小華於 T+29 秒持原憑證同步，lastSeenAt=T+29 秒。 前置同步若有，先完成並唯讀驗證 lastSeenAt；時鐘推進前確認 in_progress。只送指定目標請求。
- **輸入**：T+30 秒，小明 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000061","gameId":"{gameId}","turnNumber":3,"columnNumber":3}`。
- **觀測通道**：HTTP 回應；命令返回後首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`，在任何後續同步或其他客戶端操作前確認保存值。
- **預期輸出**：403、code=RECONNECT_EXPIRED；首次保存 result=timeout，勝方=小華。
- **必須不變**：保存棋步序列和先手等於輸入前。兩席及時間不變。
- **預期 Red**：回 403 但首讀 in_progress（DB-07 ①隔離驗證）；合約正確且排程先裁定時，此 HTTP 組可能通過。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-22 在線當前玩家落子遇對手到期

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 在線當前玩家落子遇對手到期 時未依原期限處理
- **前置條件**：環境「時鐘」與Fixture「一手棋局」；T 時已確認全部棋步，小明最後在線為 T，小華於 T+29 秒持原憑證同步，lastSeenAt=T+29 秒。 前置同步若有，先完成並唯讀驗證 lastSeenAt；時鐘推進前確認 in_progress。只送指定目標請求。
- **輸入**：T+30 秒，小華 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000062","gameId":"{gameId}","turnNumber":2,"columnNumber":3}`。
- **觀測通道**：HTTP 回應；命令返回後首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`，在任何後續同步或其他客戶端操作前確認保存值。
- **預期輸出**：409、code=GAME_FINISHED；首次保存 result=timeout，勝方=小華。
- **必須不變**：保存棋步序列和先手等於輸入前。兩席及時間不變。
- **預期 Red**：回 409 但首讀 in_progress（DB-07 ②），或接受第 2 手。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-23 雙方到期時落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 雙方到期時落子 時未依原期限處理
- **前置條件**：環境「時鐘」與Fixture「一手棋局」；T 時已確認全部棋步，小明最後在線為 T，小華最後在線也是 T。 前置同步若有，先完成並唯讀驗證 lastSeenAt；時鐘推進前確認 in_progress。只送指定目標請求。
- **輸入**：T+30 秒，小華 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000063","gameId":"{gameId}","turnNumber":2,"columnNumber":3}`。
- **觀測通道**：HTTP 回應；命令返回後首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`，在任何後續同步或其他客戶端操作前確認保存值。
- **預期輸出**：403、code=RECONNECT_EXPIRED；首次保存 result=void，勝方=空。
- **必須不變**：保存棋步序列和先手等於輸入前。兩席及時間不變。
- **預期 Red**：回 403 但首讀 in_progress（DB-07 ③）。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-24 尚未到期的離線當前玩家落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 尚未到期的離線當前玩家落子 時未依原期限處理
- **前置條件**：環境「時鐘」與Fixture「一手棋局」；T 時已確認全部棋步，小明最後在線為 T，小華於 T+1 秒持原憑證同步，lastSeenAt=T+1 秒。 前置同步若有，先完成並唯讀驗證 lastSeenAt；時鐘推進前確認 in_progress。只送指定目標請求。
- **輸入**：T+29 秒，小華 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000064","gameId":"{gameId}","turnNumber":2,"columnNumber":3}`。
- **觀測通道**：HTTP 回應；命令返回後首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`，在任何後續同步或其他客戶端操作前確認保存值。
- **預期輸出**：409、code=GAME_PAUSED；首讀 in_progress，勝方為空。
- **必須不變**：保存棋步序列和先手等於輸入前。兩席及時間不變。
- **預期 Red**：接受第 2 手或小華 lastSeenAt 變成 T+29。
- **需求依據**：FR-009、FR-010、US2-2

#### BE-25 已過期者離房仍須逾時裁定

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止 已過期者離房仍須逾時裁定 時未依原期限處理
- **前置條件**：環境「時鐘」與Fixture「一手棋局」；T 時已確認全部棋步，小明最後在線為 T，小華於 T+29 秒持原憑證同步，lastSeenAt=T+29 秒。 前置同步若有，先完成並唯讀驗證 lastSeenAt；時鐘推進前確認 in_progress。只送指定目標請求。
- **輸入**：T+30 秒，小明 呼叫 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000065"}`。
- **觀測通道**：HTTP 回應；命令返回後首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`，在任何後續同步或其他客戶端操作前確認保存值。
- **預期輸出**：403、code=RECONNECT_EXPIRED；首次保存 result=timeout，勝方=小華。
- **必須不變**：保存棋步序列和先手等於輸入前。兩席及時間不變。
- **預期 Red**：回 403 但首讀仍 in_progress（DB-08 ①）。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-26 在線者離房遇對手到期

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止 在線者離房遇對手到期 時未依原期限處理
- **前置條件**：環境「時鐘」與Fixture「一手棋局」；T 時已確認全部棋步，小明最後在線為 T，小華於 T+29 秒持原憑證同步，lastSeenAt=T+29 秒。 前置同步若有，先完成並唯讀驗證 lastSeenAt；時鐘推進前確認 in_progress。只送指定目標請求。
- **輸入**：T+30 秒，小華 呼叫 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000066"}`。
- **觀測通道**：HTTP 回應；命令返回後首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`，在任何後續同步或其他客戶端操作前確認保存值。
- **預期輸出**：200，room=null；首次保存 timeout、勝方小華，小華的有效席位已釋出。
- **必須不變**：棋局識別、棋步與先手等於輸入前，小明仍佔原席且 lastSeenAt=T。
- **預期 Red**：小華離房且回 200，首讀仍 in_progress（DB-08 ②）；若判 resignation，勝方會錯成小明。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-27 雙方到期時離房

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止 雙方到期時離房 時未依原期限處理
- **前置條件**：環境「時鐘」與Fixture「一手棋局」；T 時已確認全部棋步，小明最後在線為 T，小華最後在線也是 T。 前置同步若有，先完成並唯讀驗證 lastSeenAt；時鐘推進前確認 in_progress。只送指定目標請求。
- **輸入**：T+30 秒，小華 呼叫 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000067"}`。
- **觀測通道**：HTTP 回應；命令返回後首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`，在任何後續同步或其他客戶端操作前確認保存值。
- **預期輸出**：403、code=RECONNECT_EXPIRED；首次保存 result=void，勝方=空。
- **必須不變**：保存棋步序列和先手等於輸入前。兩席及時間不變。
- **預期 Red**：回 403 但首讀仍 in_progress（DB-08 ③）。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-28 尚未到期的離線玩家從暫停局離開

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止 尚未到期的離線玩家從暫停局離開 時未依原期限處理
- **前置條件**：環境「時鐘」與Fixture「一手棋局」；T 時已確認全部棋步，小明最後在線為 T，小華於 T+1 秒持原憑證同步，lastSeenAt=T+1 秒。 前置同步若有，先完成並唯讀驗證 lastSeenAt；時鐘推進前確認 in_progress。只送指定目標請求。
- **輸入**：T+30 秒，小華 呼叫 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000068"}`。
- **觀測通道**：HTTP 回應；命令返回後首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`，在任何後續同步或其他客戶端操作前確認保存值。
- **預期輸出**：200，room=null；首次保存 resignation、勝方小明，小華的有效席位已釋出。
- **必須不變**：棋局識別、棋步與先手等於輸入前，小明仍佔原席且 lastSeenAt=T。
- **預期 Red**：離房後首讀仍 in_progress，或把小華視為返回而得到 timeout、小華勝。
- **需求依據**：FR-010、FR-016、US2-4、FR-008

#### BE-29 過期者離房時對手還有返回時間

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止 過期者離房時對手還有返回時間 時未依原期限處理
- **前置條件**：環境「時鐘」與Fixture「一手棋局」；T 時已確認全部棋步，小明最後在線為 T，小華於 T+1 秒持原憑證同步，lastSeenAt=T+1 秒。 前置同步若有，先完成並唯讀驗證 lastSeenAt；時鐘推進前確認 in_progress。只送指定目標請求。
- **輸入**：T+30 秒，小明 呼叫 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000069"}`。
- **觀測通道**：HTTP 回應；命令返回後首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`，在任何後續同步或其他客戶端操作前確認保存值。
- **預期輸出**：403、code=RECONNECT_EXPIRED；首次保存 result=in_progress，勝方=空。
- **必須不變**：保存棋步序列和先手等於輸入前。兩席及時間不變。
- **預期 Red**：回 403 但首讀有勝方，或有效席位少了小明。等待尚未保存的差異無公開首讀。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-30 過期當前玩家落子時對手還可返回

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 過期當前玩家落子時對手還可返回 時未依原期限處理
- **前置條件**：環境「時鐘」與Fixture「二手棋局」；T 時已確認全部棋步，小明最後在線為 T，小華於 T+1 秒持原憑證同步，lastSeenAt=T+1 秒。 前置同步若有，先完成並唯讀驗證 lastSeenAt；時鐘推進前確認 in_progress。只送指定目標請求。
- **輸入**：T+30 秒，小明 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000070","gameId":"{gameId}","turnNumber":3,"columnNumber":3}`。
- **觀測通道**：HTTP 回應；命令返回後首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`，在任何後續同步或其他客戶端操作前確認保存值。
- **預期輸出**：403、code=RECONNECT_EXPIRED；首次保存 result=in_progress，勝方=空。
- **必須不變**：保存棋步序列和先手等於輸入前。兩席及時間不變。
- **預期 Red**：回 403 但首讀多一手、出現勝方或小明時間變成 T+30。等待尚未保存的差異無公開首讀。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-31 5 秒暫停拒絕合法輪次的落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止對手剛達暫離門檻仍接受己方落子
- **前置條件**：環境「時鐘」與Fixture「一手棋局」；兩席於 T 均在線。
- **輸入**：在 T+5 秒小華先同步，接著仍在 T+5 秒送 `{"operationId":"00000000-0000-4000-8000-000000000074","gameId":"{gameId}","turnNumber":2,"columnNumber":2}`。
- **觀測通道**：sync 與 moves HTTP 回應；`OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：sync 顯示 paused、小明 presence=away；moves 為 409、code=GAME_PAUSED。
- **必須不變**：同局已保存棋步序列、先手、result 與勝方等於送出前基準；以棋步重建的盤面及手數相同。
- **預期 Red**：sync 顯示可行棋，或第 2 顆棋被保存。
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
- **前置條件**：環境「時鐘」與 Fixture「一手棋局」；兩席在 T 確認後保持離線至 T+30。於 T+30 秒明確由小華持原憑證同步一次以建立已裁定前提，首讀確認 void，再停止服務。
- **輸入**：以同一資料庫重啟後，T+31 秒由小明同步並觀測，隨後小華持原憑證同步並觀測。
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
- **預期輸出**：若保存 7 手，唯一裁定為 connect_four、小明勝；若保存 6 手，唯一裁定為 resignation、小華勝。落子成功須對應 7 手組，成功離開不得改判；任何成功回傳的終局結果應與保存的單一裁定一致。
- **必須不變**：首 6 手棋步、棋局 id、先手相同。
- **預期 Red**：持久儲存同時有第 7 手與 resignation，或先回勝方小明後保存勝方小華。
- **需求依據**：FR-006、FR-008、FR-016

#### BE-38 落子不算仍有期限的玩家返回

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`、`savedGame`、`members`
- **意圖**：防止落子把可返回但仍離線的玩家當成已返回
- **前置條件**：環境「時鐘」與 Fixture「一手棋局」；小明最後在線 T，小華 T+1 秒同步完成且仍輪到小華。唯讀確認小華為 T+1、棋局 in_progress 才推進。
- **輸入**：T+30 秒小華持原憑證送 moves，operationId=O62、gameId=原局、turnNumber=2、columnNumber=3。
- **觀測通道**：HTTP 回應；命令返回後首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`，在任何後續同步或其他客戶端操作前確認保存值。
- **預期輸出**：409、code=GAME_PAUSED；首讀 result=in_progress、勝方空。
- **必須不變**：原局、棋步、先手、兩原席及最後在線值均與輸入前相同。
- **預期 Red**：收到 200，或首讀為 timeout、小華勝，小華 lastSeenAt=T+30。DB-07 ⑤獨立驗證。
- **需求依據**：FR-009、FR-010、US2-2、US2-4

#### BE-39 到期當刻同步的裁定及原席權限

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、`savedGame`、`members`
- **意圖**：防止到期同步仍將過期者當作可操作
- **前置條件**：環境「時鐘」與 Fixture「一手棋局」；每組小明最後在線 T，小華按下列資料先同步至指定時點並完成。時鐘推進前唯讀確認兩席及 in_progress。
- **輸入**：T+30 秒各組只送一個原憑證 sync。①小明，小華最後在線 T+29。②小華，小華最後在線 T+29。③小華，小華最後在線 T。④小明，小華最後在線 T+1。
- **觀測通道**：HTTP 回應；命令返回後首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`，在任何後續同步或其他客戶端操作前確認保存值。
- **預期輸出**：均為 200，youMemberId 是原呼叫者。①② finished、timeout、小華勝，① canAct=false、② canAct=true。③ finished、void、無勝方、canAct=false。④ paused、in_progress、無勝方、canAct=false。保存結果及勝方與回應一致；小華僅②時間更新為 T+30。
- **必須不變**：小明 lastSeenAt=T，原兩席、棋步、先手及棋局 ID 相同。
- **預期 Red**：到期者 canAct=true 或獲續期，或首次保存仍無應有終局。DB-09 獨立驗證裁定提交；HTTP 本案可驗等待快照。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-40 等待中的對手返回後同步勝出

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、`savedGame`、`members`
- **意圖**：防止有效返回只恢復在線卻漏判勝方
- **前置條件**：環境「時鐘」與 Fixture「一手棋局」；小華在 T+1 先以原憑證同步，小明仍為 T。T+30 小明同步，待回應 paused、canAct=false 且首讀 in_progress 後保持時鐘。
- **輸入**：同一 T+30 秒小華持原憑證送出一個 sync。
- **觀測通道**：HTTP 回應；命令返回後首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`，在任何後續同步或其他客戶端操作前確認保存值。
- **預期輸出**：200，回應原小華、finished、game.result=timeout、winnerMemberId=小華；首讀同一裁定且小華 lastSeenAt=T+30。
- **必須不變**：原房、兩原席、棋局 ID、(1,1)、先手及小明 lastSeenAt=T 保持。
- **預期 Red**：小華已續期但仍回 paused 或首讀 in_progress。DB-10 獨立驗證有序提交。
- **需求依據**：FR-010、FR-015、US2-4

#### FE-08 獨立雙頁斷線後返回或到期

- **類型**：Acceptance Journey
- **介面／seam**：F3、F2／O2、O3
- **意圖**：防止原頁無法恢復棋局或無法看到到期裁定
- **前置條件**：Fixture「雙頁一手棋局」；相互獨立的復原組與到期組；時鐘 T，雙頁完成最後一次有效同步後停住小明連線。
- **輸入**：
  1. 控制業務時間至 T+5 秒，讓小華同步，嘗試操作第 2 欄。
  2. 復原組在 T+29 秒回到原小明頁面並重整，在小華同步確認仍在線時讓小明以原身分返回。
  3. 到期組維持小明離線，小華於 T+29 秒確認在線，再在 T+30 秒接收最新狀態。
- **觀測通道**：兩間獨立房的小華畫面與原小明畫面；公開同步回應的房、席、game.id 供比對。
- **預期輸出**：
  1. 小華看到「等待重連」，棋盤鎖定，仍顯示原 1 手。
  2. 兩頁回同房、原席、同局、第 1 欄底紅 1 手，僅小華可以走第 2 手。
  3. 原小華頁顯示其勝方與對手重連逾時，棋盤鎖定且仍 1 手。
- **必須不變**：所有分支既有棋盤、房碼、暱稱、席位與手數相同。
- **預期 Red**：原頁重整取得新座位，或到期組仍可走棋。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-09 離開確認並顯示認輸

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

#### FE-10 兩席皆逾時的可見終局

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

#### BE-41 合法訊息與遞增順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房內兩頁讀出不同的訊息序列
- **前置條件**：Fixture「一手棋局」
- **輸入**：小明以 O80 傳 messageText=好，確認後小華以 O81 傳 messageText=等我。各向 POST messages 送 operationId 和 messageText。
- **觀測通道**：兩次送出回應、兩個成員的 GET messages 回應與送出前後 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：均 200；兩頁各讀到恰兩筆，以序號 1、2 排列，發訊者及暱稱依序是小明、小華，原字串逐碼位相同。
- **必須不變**：原棋步 (1,1)、棋盤、下一手（小華）及 in_progress 不變。
- **預期 Red**：兩席讀回的序號或作者順序不一致。
- **需求依據**：FR-012、FR-015、SC-005、US3-1

#### BE-42 正好一與一百碼位都可傳送

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止包含界線的合法字串遭拒
- **前置條件**：Fixture「保存兩則訊息的對局」；兩個獨立房保持時鐘 T。
- **輸入**：小華持原憑證送 POST messages，operationId=O82；兩房的 messageText 分別是單個 😀 及連續 100 個 😀。
- **觀測通道**：HTTP 收據和小明 GET messages，逐碼位比對。
- **預期輸出**：兩組均 200，receipt.message 為小華原文、sequenceNumber=3；GET 的第 3 筆與收據同值。
- **必須不變**：同房原兩筆的序號、作者及原文逐值相同。
- **預期 Red**：100 個 😀 因誤用 UTF-16 單元數而被拒絕。
- **需求依據**：FR-013

#### BE-43 空白與超長都被隔離在清單外

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止不合格文字污染原清單
- **前置條件**：Fixture「保存兩則訊息的對局」
- **輸入**：小華用獨立前提分別傳 `{"operationId":"00000000-0000-4000-8000-000000000082","messageText":"  "}` 與 `{"operationId":"00000000-0000-4000-8000-000000000083","messageText":"好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好"}`。
- **觀測通道**：HTTP 回應及小明透過 `GET /api/online/rooms/{roomId}/messages` 取得的有序 messages
- **預期輸出**：兩組都 400；空白 code=MESSAGE_BLANK，超長 code=MESSAGE_TOO_LONG；兩個 message 均有可理解原因。
- **必須不變**：小明讀到的有序 messages 等於送出前基準。
- **預期 Red**：回 200，或原兩筆外多出無效訊息。
- **需求依據**：FR-013、US3-2

#### BE-44 房外不能讀取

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

#### BE-45 房外不能寫入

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

#### BE-46 同一則訊息只提交一次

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

#### BE-47 聊天不構成確認在線

- **類型**：TDD Slice
- **介面／seam**：B4、D3／`POST /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止發訊暗中延長會員期限
- **前置條件**：Fixture「保存兩則訊息的對局」；兩席 T 最後確認在線，無前景同步。
- **輸入**：T+4 秒由小華送 `{"operationId":"00000000-0000-4000-8000-000000000086","messageText":"我回來了"}`；立即唯讀確認時間。
- **觀測通道**：POST 回應，隨即唯讀 `OnlineRoomStore.members(roomId)`、`OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：200；小華 lastSeenAt=T。
- **必須不變**：原棋步、先手及小明 lastSeenAt=T。
- **預期 Red**：發訊後首讀小華 lastSeenAt=T+4 秒。
- **需求依據**：FR-010、FR-012

#### BE-48 讀取訊息不延長在線期限

- **類型**：TDD Slice
- **介面／seam**：B4、D3／`GET /api/online/rooms/{roomId}/messages`、`members`、`savedGame`
- **意圖**：防止讀取訊息暗中延長會員期限
- **前置條件**：環境「時鐘」與 Fixture「保存兩則訊息的對局」；兩席 T 最後在線，無前景同步。
- **輸入**：在 T+4 秒小華持原憑證 GET messages 一次。
- **觀測通道**：GET 回應，隨即唯讀 `OnlineRoomStore.members(roomId)`、`OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：200、有序訊息為原兩筆，小華 lastSeenAt=T。
- **必須不變**：棋步、棋局結果、先手及小明 lastSeenAt=T。
- **預期 Red**：GET 首讀小華 lastSeenAt=T+4 秒。
- **需求依據**：FR-010、FR-012

#### BE-49 到期發訊者

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止 到期發訊者 時發訊被當成續局
- **前置條件**：環境「時鐘」與Fixture「保存兩則訊息的對局」；T 時已確認全部棋步，小明最後在線為 T，小華於 T+29 秒持原憑證同步，lastSeenAt=T+29 秒。 完成前置同步（如有），推進前先唯讀確認 in_progress 和兩席時間。無其他使用者請求。
- **輸入**：時間固定 T+30 秒，小明 呼叫 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000074","messageText":"到點"}`。
- **觀測通道**：HTTP 回應；命令返回後首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`，在任何後續同步或其他客戶端操作前確認保存值。 保存值首次確認後，由仍具資格的小華 GET messages，依合約此讀取不會評估棋局。
- **預期輸出**：403、code=RECONNECT_EXPIRED；保存 result=timeout，勝方=小華。有效席位可讀的清單恰是原兩筆。
- **必須不變**：兩席 lastSeenAt、原棋步、先手與棋局 ID 同輸入前。
- **預期 Red**：403 正確，首讀仍 in_progress，或有權小華讀到拒絕請求的「到點」。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-50 到期時在線對手發訊

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止 到期時在線對手發訊 時發訊被當成續局
- **前置條件**：環境「時鐘」與Fixture「保存兩則訊息的對局」；T 時已確認全部棋步，小明最後在線為 T，小華於 T+29 秒持原憑證同步，lastSeenAt=T+29 秒。 完成前置同步（如有），推進前先唯讀確認 in_progress 和兩席時間。無其他使用者請求。
- **輸入**：時間固定 T+30 秒，小華 呼叫 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000075","messageText":"到點"}`。
- **觀測通道**：HTTP 回應；命令返回後首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`，在任何後續同步或其他客戶端操作前確認保存值。 保存值首次確認後，由仍具資格的小華 GET messages，依合約此讀取不會評估棋局。
- **預期輸出**：200；保存 result=timeout，勝方=小華。訊息收據及 GET 都是第 3 筆、發送者小華、原文「到點」；room.status=finished。
- **必須不變**：兩席 lastSeenAt、原棋步、先手與棋局 ID 同輸入前。原兩筆及其順序、原作者保持。
- **預期 Red**：訊息已收但首個保存讀仍是 in_progress，或小華 lastSeenAt 變成 T+30。若排程先完成，此案對漏存可能仍通過。
- **需求依據**：FR-010、FR-012、FR-016

#### BE-51 兩席到期的發訊

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame`、`members`
- **意圖**：防止 兩席到期的發訊 時發訊被當成續局
- **前置條件**：環境「時鐘」與Fixture「保存兩則訊息的對局」；T 時已確認全部棋步，小明最後在線為 T，小華最後在線也是 T。 完成前置同步（如有），推進前先唯讀確認 in_progress 和兩席時間。無其他使用者請求。
- **輸入**：時間固定 T+30 秒，小華 呼叫 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000076","messageText":"到點"}`。
- **觀測通道**：HTTP 回應；命令返回後首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`，在任何後續同步或其他客戶端操作前確認保存值。
- **預期輸出**：403、code=RECONNECT_EXPIRED；首讀 result=void、勝方空；拒絕回應不含房內訊息。
- **必須不變**：兩席 lastSeenAt、原棋步、先手與棋局 ID 同輸入前。
- **預期 Red**：403 正確，首讀仍 in_progress，或原席時間被重設。拒絕後是否暗增訊息無公開讀取證據。
- **需求依據**：FR-010、FR-016

#### BE-52 另一席到期時仍在期限內的離線者發訊

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止 另一席到期時仍在期限內的離線者發訊 時發訊被當成續局
- **前置條件**：環境「時鐘」與Fixture「保存兩則訊息的對局」；T 時已確認全部棋步，小明最後在線為 T，小華於 T+1 秒持原憑證同步，lastSeenAt=T+1 秒。 完成前置同步（如有），推進前先唯讀確認 in_progress 和兩席時間。無其他使用者請求。
- **輸入**：時間固定 T+30 秒，小華 呼叫 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000077","messageText":"到點"}`。
- **觀測通道**：HTTP 回應；命令返回後首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`，在任何後續同步或其他客戶端操作前確認保存值。 保存值首次確認後，由仍具資格的小華 GET messages，依合約此讀取不會評估棋局。
- **預期輸出**：200；保存 result=in_progress，勝方=空。訊息收據及 GET 都是第 3 筆、發送者小華、原文「到點」；room.status=paused。
- **必須不變**：兩席 lastSeenAt、原棋步、先手與棋局 ID 同輸入前。原兩筆及其順序、原作者保持。
- **預期 Red**：小華送訊後首讀為 timeout、小華勝或小華時間變成 T+30；若只略過保存 paused，首讀可能不具差異。
- **需求依據**：FR-010、FR-012、FR-016

#### BE-53 到期者發訊時對手還可返回

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止 到期者發訊時對手還可返回 時發訊被當成續局
- **前置條件**：環境「時鐘」與Fixture「保存兩則訊息的對局」；T 時已確認全部棋步，小明最後在線為 T，小華於 T+1 秒持原憑證同步，lastSeenAt=T+1 秒。 完成前置同步（如有），推進前先唯讀確認 in_progress 和兩席時間。無其他使用者請求。
- **輸入**：時間固定 T+30 秒，小明 呼叫 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000078","messageText":"到點"}`。
- **觀測通道**：HTTP 回應；命令返回後首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`，在任何後續同步或其他客戶端操作前確認保存值。 保存值首次確認後，由仍具資格的小華 GET messages，依合約此讀取不會評估棋局。
- **預期輸出**：403、code=RECONNECT_EXPIRED；保存 result=in_progress，勝方=空。有效席位可讀的清單恰是原兩筆。
- **必須不變**：兩席 lastSeenAt、原棋步、先手與棋局 ID 同輸入前。
- **預期 Red**：403 正確但小華讀到第 3 筆，或首讀出現勝方／小明獲續期；保存 paused 遺漏可能無此讀取差異。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-54 終局與聊天跨重啟保存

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

#### FE-11 房內交換訊息與原頁重整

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

#### FE-12 聊天顯示原樣文字

- **類型**：TDD Slice
- **介面／seam**：F4／O4
- **意圖**：防止把訊息標記當成格式解讀
- **前置條件**：Fixture「雙頁一手棋局」
- **輸入**：小明在聊天輸入 `<b>將軍</b>` 並傳送。
- **觀測通道**：小華聊天清單顯示的文字及該筆內容的可見結構。
- **預期輸出**：可見完整文字 `<b>將軍</b>`，以普通文字顯示。
- **必須不變**：棋盤、手數及下一手小華不變。
- **預期 Red**：只顯示粗體「將軍」而沒有角括號文字。
- **需求依據**：FR-014、US3-3

#### FE-13 不合規文字仍可修正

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
| NFR-001 | 落子確認成功後 2 秒內，對手看見棋步與新回合 | TDD Slice 的單次時間斷言 | FE-07 | 規格給每次確認的固定門檻。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | DB-02、BE-03、BE-20、FE-04 |
| FR-003 | US1 | DB-03、BE-05、FE-01 |
| FR-004 | US1 | BE-07、FE-01、FE-02、FE-03 |
| FR-005 | US1 | DB-04、BE-07、BE-10、BE-11、BE-12、BE-13、BE-16、FE-01 |
| FR-006 | US1、US2 | BE-15、BE-17、BE-18、FE-01、BE-37 |
| FR-007 | US1 | BE-19、BE-20、FE-04 |
| FR-008 | US2 | BE-28、BE-32、BE-37、FE-09 |
| FR-009 | US2 | DB-05、DB-07、DB-12、BE-24、BE-31、BE-38、FE-08 |
| FR-010 | US2、US3 | DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-33、BE-34、BE-36、BE-38、BE-39、BE-40、FE-08、FE-10、BE-47、BE-48、BE-49、BE-50、BE-51、BE-52、BE-53 |
| FR-011 | US1、US2、US3 | BE-06、DB-06、BE-33、BE-34、BE-35、FE-08、BE-54 |
| FR-012 | US3 | BE-41、BE-46、BE-47、BE-48、BE-50、BE-52、FE-11 |
| FR-013 | US3 | BE-42、BE-43、BE-44、BE-45、BE-49、BE-53、FE-11、FE-13 |
| FR-014 | US3 | FE-12 |
| FR-015 | US1、US2、US3 | DB-01、DB-03、DB-04、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、BE-32、BE-33、BE-34、BE-39、BE-40、FE-08、BE-41、BE-46、BE-54、FE-11 |
| FR-016 | US1、US2、US3 | DB-01、DB-02、DB-03、DB-04、BE-02、BE-04、BE-05、BE-06、BE-08、BE-09、BE-14、BE-21、BE-22、BE-23、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-32、BE-34、BE-35、BE-37、BE-45、BE-46、BE-49、BE-50、BE-51、BE-52、BE-53 |
| FR-017 | US1 | FE-05 |
| FR-018 | US1 | FE-06 |
| NFR-001 | US1 | FE-07 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-07 |
| SC-003 | US1 | DB-04、BE-08 |
| SC-004 | US3 | BE-54、FE-11 |
| SC-005 | US3 | BE-41、BE-44、FE-11 |
| US1-1 | US1 | BE-01、BE-02、FE-01 |
| US1-2 | US1 | BE-03、BE-20、FE-04 |
| US1-3 | US1 | BE-05、FE-01 |
| US1-4 | US1 | BE-07、FE-01、FE-02、FE-03、FE-07 |
| US1-5 | US1 | BE-10、BE-11、BE-12、BE-13、BE-16 |
| US1-6 | US1 | BE-15、BE-17、BE-18、FE-01 |
| US1-7 | US1 | BE-19、BE-20 |
| US1-8 | US1 | FE-05、FE-06 |
| US2-1 | US2 | BE-32、FE-09 |
| US2-2 | US2 | DB-05、DB-07、DB-12、BE-24、BE-31、BE-38、FE-08 |
| US2-3 | US2 | DB-06、BE-33、BE-35、FE-08 |
| US2-4 | US2 | DB-07、DB-08、DB-09、DB-10、DB-11、BE-21、BE-22、BE-23、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-34、BE-38、BE-39、BE-40、FE-08、FE-10 |
| US3-1 | US3 | BE-41、FE-11 |
| US3-2 | US3 | BE-43、BE-44、BE-45、FE-11、FE-13 |
| US3-3 | US3 | FE-12 |

- FR-017、FR-018、NFR-001、SC-001、SC-002 由瀏覽器量度指定模式或可見狀態，後端回應無法斷言畫面內容及延遲。
- FR-016、SC-003 的交易競合由後端驗證，瀏覽器按鈕及傳輸時機不足以穩定安排同操作併發。FR-005 的無效手由後端斷言，畫面已阻止無資格送出。
- FR-013 的輸入回饋由畫面驗證，房外鑑權由 HTTP 驗證。FR-014 的渲染由瀏覽器驗證，HTTP 文字回應不足以確認其畫面呈現。

## 風險與未涵蓋

- 只用參考宣告及規劃文件描述待建能力，應用接線、排程實際啟用及效能需待實作執行。格式查核只驗文件。
- FE-07 驗證指定本機條件及一次確認，規格未定義統計比例。外部網路延遲及抽籤分布沒有門檻。
- FR-017 驗證兩個既有模式的入口、基本輪替及電腦回合。既有人機策略細節的樣本和判準未隨規劃提供。
- HTTP 錯誤只比對合約已列的狀態與代碼及提示存在。除 UI 計畫給定的文字，合約沒有固定 message 原文。
- 隔離環境缺少可實證的儲存部分失敗注入點及指定故障時點；交易回滾的故障情境未涵蓋。兩個併發請求不主張固定鎖取得順序。


- 期限 HTTP 案例的首讀可以識別尚未被補寫的錯誤，無法排除 online 排程在門檻之後、首讀之前完成同一裁定。獨立 Store 案例可檢驗該公開資料邊界的提交責任，無法證明服務層是否實際呼叫它。服務與 HTTP 的歸因缺少可查證的排程隔離或獨立寫入者順序證據。實際排程接線與定時頻率未驗證。只移動業務時鐘不足以確定誰先寫入。
- 等待的驗證範圍以公開回應的 paused、讀到的原時間與 in_progress 為限。缺獨立唯讀的已存房間狀態；拒絕支線無房間快照。若命令跳過保存等待，後續同步或評估可能補做；不得把 savedGame 首讀標為證明已保存 paused。具資格離開已完成 resignation 的分支，公開終態也無法揭露中途等待是否實際寫入。
- 雙方均到期的發訊拒絕可驗 403、無洩露、時間與作廢。已知公開 Store 無訊息唯讀，合約也沒有這個情境仍具讀取資格的測試身分，無法證明拒絕後沒有暗增訊息。其他發訊分支由仍具資格的原席讀取。
- 資料層拒絕的確切回傳、例外種類與 HTTP 對映未由參考宣告確立。資料層比對已提交效果，整合組依 HTTP 合約驗證拒絕碼。不藉私有欄位或查表推斷公開回傳。
- 跨房快照需可控制交付且確實比受測版號大。若無法用真服務取得符合版號關係的回應，待具備合約快照可控交付後才驗此分支。晚到同房低版本仍有既有案例。

### 反例重查

| 原可穿透的行為 | 修訂後的可辨識斷言 |
| --- | --- |
| 落子／離房先正確拒絕，靠別的寫入者補裁定 | DB-07 ①～③、DB-08 ①～③ 在唯一目標命令結束後、無第二寫入者的首讀必須分別得到 timeout 或 void。BE-21～23、25～27 同時保留原 HTTP 狀態、回應與保存效果。 |
| 同步給正確快照但不提交，或依賴下一次同步 | DB-09 ①～③ 的首讀要讀到該次終局。DB-10 先明確讀到無終局，再確認小華仍能返回並當次提交小華勝；DB-11 ③在兩個截止點間唯讀並確認到期順序。BE-39、40 保留原席資格和實際快照。 |
| 定時評估漏寫，由下一個請求補寫 | DB-11 不送後續請求即取首讀；任何應裁定組仍 in_progress 都會失敗。 |
| 發訊正確回覆，但需要排程補裁定 | BE-49～53 保留 HTTP 與合法席位可讀的訊息副作用；現有能力缺獨立的等價寫入入口，風險段列明哪些歸因、已存 paused 或雙方到期後的訊息副作用仍不可判定。 |
| 原準備回傳在重送時變更、有效席位被換、其他房較高版本覆蓋畫面、同一識別跨目標重新生效 | 分別由 DB-03 的每次 gameId、BE-07 的會員首讀、FE-03 首次交付後畫面、BE-09 的衝突回應與兩房原狀斷言識別。 |
