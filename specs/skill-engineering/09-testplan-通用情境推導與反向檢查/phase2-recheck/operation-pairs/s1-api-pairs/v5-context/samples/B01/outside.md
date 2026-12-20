# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：專案相對路徑 `specs/001-connect-four-online/` 下的 spec.md、plan.md、research.md、techstack.md、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md。公開能力另核對專案內 reference/connect-four。候選比較見同層 [candidates.md](candidates.md)。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管、歷史列表。spec.md 的 Out of Scope 已排除。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 先建立房間、席位、棋局、落子、同步 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 用原席位、一手棋與同步建立確切重連前提 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 用原席位、已確認棋步及重啟與期限環境驗聊天室 |

- 資料與 HTTP 場景使用當前或已驗證的入口。每案重建 fixture，使用相同資料庫重啟的案例保留自己的資料。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3.3 O1/O3/O5、§4–5 等候與模式 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §3.3 O2、§4–5 棋盤與舊畫面 | US1、US2 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3.3 O3、§4–5 離房及恢復 | US1、US2 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3.3 O4、§4–5 訊息與輸入 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml → createRoom、joinRoom、markReady | US1、US2 | 後端與資料 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml → playMove | US1、US2 | 後端與資料 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml → syncRoom、leaveRoom；plan.md 定時評估 | US1、US2、US3 | 後端與資料 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml → sendMessage、listMessages | US3 | 後端與資料 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml → d1_room_membership | US1、US2、US3 | 後端與資料 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml → d2_game | US1、US2、US3 | 後端與資料 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml → d3_presence | US1、US2、US3 | 後端與資料 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml → d4_messages | US3 | 後端與資料 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端與資料 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5／Spring Boot Test／Testcontainers MySQL，公開 Java 存取與 HTTP | `mvn -f connect-four/backend/pom.xml verify` |
| 瀏覽器 | F1、F2、F3、F4 | Playwright Chromium，真服務、獨立分頁 | `npm --prefix connect-four/frontend run test:e2e` |

命令與測試層級取自 research.md §4、techstack.md。版面、延遲與前端狀態在瀏覽器的公開邊界驗證。D4 無已宣告的直接訊息資料存取方法，使用 B4 唯讀清單及重啟後重新讀取。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| 公開 seam | 介面 | 能抓到 | 抓不到與最早可用位置 |
| --- | --- | --- | --- |
| `OnlineRoomStore.registerRoom/addMember`、`members(roomId)` | D1、D3 | 席位及在線時間未保存、席位數不符 | HTTP 驗證與翻譯；US1 DB-01 開始建立，US2 時間案例驗進階讀值 |
| `createGame/addMove`、`moves(gameId)`、`savedGame(roomId)` | D2 | 跨連線棋局或棋步、勝方與結果未保存 | UI、HTTP 授權、房間 paused 保存值；US1 DB-03 起 |
| `OnlineRoomStore.assessRooms/sync/play/leave` | D1、D2、D3 | 缺少裁定提交、續期錯誤、拒絕時吞掉期限效果 | HTTP／排程接線、訊息命令、未公開的房間保存狀態；US2 第一個 DB Slice 起 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1 | 准入、席位競爭、重送、單一開局 | 不能證明 UI 顯示、網路延遲；US1 首批 BE 逐步建立 |
| `POST /api/online/rooms/{roomId}/moves` | B2 | 重力、手數、拒絕、單手收據、棋局結果 | 無獨立排程證據時，不能歸因期限處理；US1 BE-11 起 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3 | 實際授權、等待、返回、離房、重啟、結果回覆 | sync 會評估並可能寫入，不能當裁定首次唯讀；US1 離房及同步 BE 起 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | 房內權限、內容、收據、原序、跨重啟可讀 | 無法歸因定時與發訊由誰寫入；US3 首個 BE 起 |
| 模式、兩頁入房、準備、棋盤與房間回應交付 | F1、F2 | 可操作性、整合接線、舊版本、勝負、雙頁時間 | 交易提交先後；US1 FE-01 起 |
| 原頁重整與確認離房 | F3 | 原座、暫離、裁定、鎖盤與認輸顯示 | 排程事前處理與實際保存時間；US2 FE-06 起 |
| 畫面聊天室與房外頁 | F4 | 原樣文字、發訊者與順序、房外隔離 | 不能憑顯示判斷交易；US3 FE-08 起 |

開發中的 seam 依合約分批可用。下列比較沿用 [candidates.md](candidates.md) 的各情境。

- **定時本身**。同房未裁定且不接受玩家請求，以獨立 Store 連線呼叫 assessRooms。同步可能續期，落子、離房與發訊都含其他命令資格，Domain.evaluate 只算結果，這些均缺定時原入口的完整效果。排程呼叫的服務接線無足夠控制，見風險。
- **同步**。HTTP 與由原頁發出的同操作覆蓋授權、傳輸及畫面。帶 authorization 的 Service.sync 宣告存在，其完整建構與排程外啟動未確認。Store.sync 保留原雜湊、相同時間與房間交易，待能驗證交易後可在關閉 HTTP 的路徑證明該次提交。Domain.checkIn 無交易。逾期席、尚可回來的席位、雙到期各有獨立時序；旁觀者與只讀不能替代原角色。
- **落子與離房**。同一輸入的 UI、HTTP、授權 Service 與對應 Store 逐層存在，只有 Store 有證據能獨立建構連線。Domain.play/resign/finish 及 Store.addMove 均不保存同一套期限與授權效果。保留原 HTTP 案，並各以有權席、輪到席、離開者及期限組合執行獨立 Store；同一時間的對手 sync、定時、離房、行棋、發訊均禁止介入隔離案。
- **發訊**。F4 傳送與 B4 POST 可執行同一命令；目前無公開授權 Service 或 Store 發訊的可確認簽名。B4 GET、members/savedGame 只取證。B3 sync、排程、B2 moves、B3 leave、另一則訊息可先改結果。因此保留傳輸、內容及已保存裁定斷言，記錄歸因缺口。
- **首讀**。所有需要歸因的狀態在其他操作前由獨立連線讀保存結果；members、moves、savedGame 實作摘錄為 SELECT。若只觀察 sync 最終輸出，會由樂觀恢復或同次同步重評掩蓋遺漏。用 GET messages 首先讀訊息清單並保持原授權；逾期雙席的拒絕案不依賴過期者可取得訊息清單，只有在仍有會籍的讀者可用時核對清單。

## 測試資料與環境

### 環境

- **資料隔離**。使用 MySQL 8.4、隔離資料庫 connect_four_test。每個案例用重新遷移的乾淨庫；需重啟的一案才重用該案資料庫。API 在隔離環境（固定雙頁服務 8194/5194，直接後端整合可用個別動態埠）。
- **識別**。HTTP 一律取實際回應的 R、C、M、H、G。獨立測試輸入 G2 為已知不同 UUID。直接 Store 自行供應 R/M/H/G，分別為固定 UUID 尾段 000000000101、000000000102、000000000103、000000000104（前綴 00000000-0000-4000-8000-），G2 尾段 000000000105。Oxx 指 UUID 前綴 10000000-0000-4000-8000- 加補零到 12 位的十進位 xx。小明、小華、小美各用獨立高熵座位 Bearer；HM/HH 用相同原憑證的雜湊。Qxx 是對應操作的標準請求雜湊，依 D1 收據約定。POST 的 O/G/手/欄順序對應 JSON 的 operationId/gameId/turnNumber/columnNumber；O/暱稱與 O/C/暱稱對應建房與加入合約欄位；O/文字對應 operationId/messageText。
- **時間與首手**。固定 T0=2026-12-13T00:00:00Z，除指定案例外時間不前進且明紅先；抽籤分支另固定黃先。登入的在線時間在跨門檻前以原席位同步設定並唯讀確認。隔離 Store 案關閉 online HTTP context，停掉所有背景寫入及瀏覽器，然後才推進 Clock 並執行單一命令。精度以 D3 UTC 微秒為界。
- **雙頁**。Chromium 獨立前景頁與各自座位憑證，真後端、無人工網路延遲。記錄送出方確認成功到對手頁面新棋步與回合呈現的單調時間差。量測用加入後獨立房，首手固定明；首手由同期兩頁的回合提示核對。
- **回應順序**。舊回應為同房、實際已取得的較低 revision；延後其對畫面的交付，確認較新畫面已呈現才交舊回應。保留真服務正常交付的 Journey。此控制為待建測試環境能力。
- **受控斷線**。限制一頁網路與同步，另一頁保持前景並在其在線窗口內同步；以可控業務時鐘精確到達門檻。保持原頁座位憑證。取證只允許列出的動作；輪詢發生的歸因限制見風險。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 資料層單席 | 房 R、明 M、紅席；固定房碼 K7M4PX | DB 公開 registerRoom(R,"K7M4PX",M,"小明",HM,O01,Q01,T0) | US1 DB-01 之後 |
| 資料層雙席 | R 中 M 紅、H 黃 | 「資料層單席」＋公開 addMember(R,H,"小華",yellow,HH,T0) | US1 DB-02 之後 |
| 單席 | R、C、M；小明一席 | 明 POST /api/online/rooms：O01/小明，以 room.id、room.code、youMemberId 命名 R/C/M | US1 BE-01 之後 |
| 雙席等候 | 原房 R，明紅華黃 | 「單席」＋華 POST /api/online/rooms/join：O02/C/小華，以 youMemberId 命名 H | US1 BE-02 之後 |
| 一人準備 | 明 ready，華未準備 | 「雙席等候」＋明對 `POST /api/online/rooms/{roomId}/ready` 送 O04 | US1 BE-05 之後 |
| 紅先空盤 | 明先手；R 中棋局 G、0 手 | 「雙席等候」；明、華在 T0 用 O04/O05 呼叫 `POST /api/online/rooms/{roomId}/ready`，以回傳 game.id 命名 G | US1 BE-06 之後 |
| 紅先一手 | (欄 1, 底列) red、輪華 | 「紅先空盤」＋明在 T0 送 `POST /api/online/rooms/{roomId}/moves` O11/G/1/1 | US1 BE-11 之後 |
| 第 3 欄已滿 | 欄 3 有 6 顆、輪明 | 「紅先空盤」，兩席交替在 T0 送 `POST /api/online/rooms/{roomId}/moves` O11 至 O16、手數 1～6、全選第 3 欄 | US1 BE-11 之後 |
| 七手直連四 | 明勝、紅棋在第 1 欄直連四 | 「紅先空盤」，兩席交替在 T0 送 `POST /api/online/rooms/{roomId}/moves` O11 至 O17、手數 1～7，欄依棋譜表直連四 | US1 BE-22 之後 |
| 期限棋局 | R/G 與一手、輪華；最後在線初始 T0 | 「紅先一手」；T0 明與華各 `POST /api/online/rooms/{roomId}/sync` 一次；需要錯開時間時，先讓指定 H 於 T0+ 指定秒數再同步，輸入後不允許其他報到 | US1 BE-27 之後 |
| 雙頁開局 | 原頁小明紅先，小華黃 | 兩個獨立前景頁由「線上雙人」開房/加入，暱稱小明/小華，取實際房碼；雙方按「準備」 | US1 FE-01 之後 |
| 兩則訊息 | 一手棋，序號 1 小明、2 小華 | 「期限棋局」於 T0 明用 `POST /api/online/rooms/{roomId}/messages` 送 O61/"<b>將軍</b>"，華送 O62/"換你" | US3 BE-51 之後 |

棋譜的欄從 1 起算，明先，交替落子。滿欄設定六步均下第 3 欄。下列各譜以重力重播，前綴無終局，最後一手為指定結果。

| 棋譜 | 欄序 |
| --- | --- |
| 橫連四 | 1、7、2、7、3、6、4 |
| 左下至右上 | 6、5、3、5、2、2、6、6、5、4、4、4、5、2、6 |
| 左上至右下 | 4、2、5、3、6、3、4、2、2、5、2、6、2、4、3 |
| 直連四 | 1、2、1、2、1、2、1 |
| 滿盤和局 | 5、4、4、4、4、7、4、5、2、2、5、5、5、7、3、2、3、2、4、3、2、1、6、5、1、2、1、1、3、3、3、7、7、7、6、1、6、7、1、6、6、6 |
| 滿盤連四 | 5、3、2、7、4、6、3、5、7、4、7、6、2、1、7、3、4、2、4、5、1、6、1、7、2、3、6、7、1、1、2、6、6、5、1、4、3、2、5、4、5、3 |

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

- 「等於」是逐欄值相等。棋步、棋盤與訊息依順序比對。席位集合的「恰好」比數量、身分及顏色，順序不計。
- 「仍」、「原」為從入參或輸入前公開快照取得的基準，首讀用獨立連線。棋盤用自頂往底的 6×7 陣列，座標敘述的列由底往上，欄由左往右。
- 「回應不含」查欄位及實際內容。錯誤以合約 HTTP status/code 比對，畫面文字依 UI 表；如未固定合約的拒絕優先序，只比對拒絕、原盤及相符的結果。
- 秒數門檻以確認成功為起點，條件是 elapsed ≤ 2000 ms。

### US1 與朋友從建房玩到終局

#### DB-01 註冊後由新連線讀回席位

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.registerRoom`、`members(roomId)`
- **意圖**：防止建房成功卻未持久化初始席位
- **前置條件**：環境段「資料隔離」及「識別」
- **輸入**：直接 registerRoom(R, "K7M4PX", M, "小明", HM, O01, Q01, T0)，完成後用另一連線讀 members(R)
- **觀測通道**：獨立資料連線的首次唯讀 `members(roomId)`
- **預期輸出**：恰好一筆 (M, 小明, red, false, T0)
- **必須不變**：無，輸入前這個案例沒有可比對的房間
- **預期 Red**：讀回空清單
- **需求依據**：FR-001、FR-015

#### DB-02 房內第二席能從新連線讀回

- **類型**：TDD Slice
- **介面／seam**：D1／`addMember`、`members(roomId)`
- **意圖**：防止第二席寫入後無法復原
- **前置條件**：Fixture「資料層單席」
- **輸入**：addMember(R,H,"小華",yellow,HH,T0)，由新連線讀 members(R)
- **觀測通道**：獨立資料連線的首次唯讀 `members(roomId)`
- **預期輸出**：恰好兩席，第二席為 (H, 小華, yellow, false, T0)
- **必須不變**：M 的原席位資料
- **預期 Red**：首讀只有小明
- **需求依據**：FR-015

#### DB-03 棋局與棋步可由新連線重建

- **類型**：TDD Slice
- **介面／seam**：D2／`createGame`、`addMove`、`savedGame(roomId)`
- **意圖**：防止已持久化的棋步在新連線中消失
- **前置條件**：Fixture「資料層雙席」
- **輸入**：建立 createGame(R,G,M,T0) 後加 addMove(G,1,1)，再用另一連線讀 savedGame(R)
- **觀測通道**：獨立資料連線的首次唯讀 `savedGame(roomId)`
- **預期輸出**：棋局 G、先手 M、棋步恰好 (G,1,1)、結果 in_progress、勝方空值
- **必須不變**：先前建立的房間識別 R
- **預期 Red**：棋局 G 的棋步清單為空
- **需求依據**：FR-015

#### BE-01 建房分配第一席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止建房回應欠缺可分享房碼
- **前置條件**：環境段「資料隔離」及「識別」
- **輸入**：小明送 `POST /api/online/rooms`，`{operationId: O01, nickname: 小明}`
- **觀測通道**：HTTP 回應
- **預期輸出**：201，room.code 為非空字串，room.status=waiting，members 只有小明且 youMemberId 指向該席
- **必須不變**：無，輸入前這個案例沒有可比對的房間
- **預期 Red**：201 但 room.code 為空字串
- **需求依據**：FR-001、US1-1

#### BE-02 加房只填原房第二席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止加房另建一間房
- **前置條件**：Fixture「單席」
- **輸入**：小華送 `{operationId: O02, code: C, nickname: 小華}`
- **觀測通道**：HTTP 回應、獨立資料連線的首次唯讀 `members(roomId)`
- **預期輸出**：201，room.id=R，members 恰好小明、小華且席色相異，youMemberId 為小華
- **必須不變**：小明的席位識別與暱稱
- **預期 Red**：201 但 room.id 與 R 不同
- **需求依據**：FR-001、US1-1

#### BE-03 最後空位只能成交一次

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止競爭加入分配第三席
- **前置條件**：Fixture「單席」
- **輸入**：小華、小美各以自己的 Bearer 同時提交 `{operationId: O02, code: C, nickname: 小華}` 與 `{operationId: O03, code: C, nickname: 小美}`，兩次請求同時在途
- **觀測通道**：兩個 HTTP 回應、獨立資料連線的首次唯讀 `members(roomId)`
- **預期輸出**：恰好一個 201，另一個 409 ROOM_FULL。首次讀回小明與獲准者共兩席
- **必須不變**：小明原席
- **預期 Red**：兩次均收到 201
- **需求依據**：FR-002、FR-016、US1-2

#### BE-04 不存在的房碼拒絕加入

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止未知房碼建立席位
- **前置條件**：Fixture「單席」
- **輸入**：小華送 `{operationId: O02, code: "NO-ROOM", nickname: 小華}`
- **觀測通道**：HTTP 回應及 members(R)
- **預期輸出**：404 ROOM_NOT_FOUND
- **必須不變**：原房仍只有小明
- **預期 Red**：201 且回傳新席
- **需求依據**：FR-002、US1-2

#### BE-05 首次準備只設一席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止第一位準備就開局
- **前置條件**：Fixture「雙席等候」
- **輸入**：小明送 `{operationId: O04}`
- **觀測通道**：HTTP 回應與 獨立資料連線的首次唯讀 `savedGame(roomId)`
- **預期輸出**：200，room.status=waiting，小明 ready=true，小華 ready=false，room.game=null 且無已保存棋局
- **必須不變**：R 與兩席身分
- **預期 Red**：room.game 已出現棋局
- **需求依據**：FR-003、US1-3

#### BE-06 雙方準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止最後一席確認時多開一局
- **前置條件**：Fixture「雙席等候」；環境段「時間與首手」
- **輸入**：在獨立的紅先、黃先環境各讓兩位帶 O04/O05 同時準備，並以同 Bearer/O05 重送小華的準備，再用 O06 重按。首次準備均在 T0
- **觀測通道**：HTTP 回應及 savedGame(R)
- **預期輸出**：只出現一個 game.id；開局盤 42 空格，moveCount=0，首手與當前玩家等於該環境的指定席；O05 重送收據完全相同；同房後續沒有新 game.id
- **必須不變**：兩席身分
- **預期 Red**：重按後出現第二個 game.id
- **需求依據**：FR-003、FR-016、US1-3

#### BE-07 重送同一操作沿用原席收據

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`、`POST /api/online/rooms/join`
- **意圖**：防止回應遺失重送時重配座位
- **前置條件**：Fixture「雙席等候」
- **輸入**：兩個獨立樣本分別由小明重送 O01/小明、小華重送 O02/C/小華，模擬客戶端未處理最初回應
- **觀測通道**：HTTP 回應及 members(R)
- **預期輸出**：皆 201，逐欄等於首次收據，回應對應原 room.id 與 youMemberId
- **必須不變**：仍恰好 M、H 兩席
- **預期 Red**：同一操作回了另一房或另一席的收據
- **需求依據**：FR-016

#### BE-08 同操作 ID 改請求被拒

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止同一建房操作識別被另一輸入改寫
- **前置條件**：Fixture「單席」
- **輸入**：小明送 `{operationId: O01, nickname: 小美}`
- **觀測通道**：HTTP 回應及 members(R)
- **預期輸出**：409 OPERATION_CONFLICT
- **必須不變**：原席暱稱小明及原房、原成員識別
- **預期 Red**：201 且房間或暱稱改變
- **需求依據**：FR-016

#### BE-09 等候離房釋位並清除準備

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止等候房補位承接前一組的準備
- **前置條件**：Fixture「一人準備」
- **輸入**：小華送 `{operationId: O06}`；首次唯讀後，小美送 `{operationId: O03, code: C, nickname: 小美}`
- **觀測通道**：離房與加入 HTTP 回應；加入前首次 members(R)
- **預期輸出**：離房 200，原華席不再有效且明 ready=false；補位 201、room.id=R，只有小明小美，兩席 ready=false 且 game=null
- **必須不變**：小明識別與房碼
- **預期 Red**：小美加入後小明仍 ready=true
- **需求依據**：FR-007、US1-7

#### BE-10 最後離房使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止最後離房後舊碼仍可補位
- **前置條件**：Fixture「單席」
- **輸入**：小明以 O06 送離房並重送；小美以 O03/C/小美嘗試加入
- **觀測通道**：HTTP 回應、members(R)
- **預期輸出**：離房 200、原收據相同且重送 room=null；小美 404 ROOM_NOT_FOUND，無活躍席位
- **必須不變**：無，原房唯一席須解除
- **預期 Red**：小美收到 201
- **需求依據**：FR-002、FR-007、FR-016、US1-7

#### BE-11 合法落子套用重力及輪次

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止已確認棋步落到錯格或未推進這一回合
- **前置條件**：Fixture「紅先空盤」
- **輸入**：小明送 O11/G/1/1，小華送 O12/G/2/1
- **觀測通道**：HTTP 回應與 獨立資料連線的首次唯讀 `savedGame(roomId)`
- **預期輸出**：兩次 200。底列第 1 欄 red、其上 yellow，其餘空；第二手 receipt.move 為 (2,1,2,yellow)、moveCount=2、currentMemberId=M、turnNumber=3；已保存棋步依序 (1,1)、(2,1)
- **必須不變**：第一手棋子在第二手前後值相同；原棋局 G
- **預期 Red**：第二手堆疊位置仍是第 1 列
- **需求依據**：FR-004、FR-005、FR-015、US1-4

#### BE-12 非當前席遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止非當前席的輸入被當成合法落子
- **前置條件**：Fixture「紅先空盤」；時間保持 T0
- **輸入**：小華 O11/G/1/1
- **觀測通道**：HTTP 回應、獨立資料連線的首次唯讀 `savedGame(roomId)`
- **預期輸出**：409 WRONG_TURN，首讀保存狀態無新棋步
- **必須不變**：原棋步與結果；回應含盤或手數時亦維持原值
- **預期 Red**：盤出現小華的棋子
- **需求依據**：FR-005、US1-5

#### BE-13 錯誤手數遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止錯誤手數的輸入被當成合法落子
- **前置條件**：Fixture「紅先一手」；時間保持 T0
- **輸入**：小華 O12/G/1/2
- **觀測通道**：HTTP 回應、獨立資料連線的首次唯讀 `savedGame(roomId)`
- **預期輸出**：409 STALE_TURN，首讀保存狀態無新棋步
- **必須不變**：原棋步與結果；回應含盤或手數時亦維持原值
- **預期 Red**：落下第二顆棋子
- **需求依據**：FR-005、US1-5

#### BE-14 不同棋局識別遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止不同棋局識別的輸入被當成合法落子
- **前置條件**：Fixture「紅先空盤」；時間保持 T0
- **輸入**：小明 O11/G2/1/1
- **觀測通道**：HTTP 回應、獨立資料連線的首次唯讀 `savedGame(roomId)`
- **預期輸出**：409 STALE_TURN，首讀保存狀態無新棋步
- **必須不變**：原棋步與結果；回應含盤或手數時亦維持原值
- **預期 Red**：在 G 上增加一手
- **需求依據**：FR-005、US1-5

#### BE-15 滿欄遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿欄的輸入被當成合法落子
- **前置條件**：Fixture「第 3 欄已滿」；時間保持 T0
- **輸入**：小明 O17/G/7/3
- **觀測通道**：HTTP 回應、獨立資料連線的首次唯讀 `savedGame(roomId)`
- **預期輸出**：409 COLUMN_FULL，首讀保存狀態無新棋步
- **必須不變**：原棋步與結果；回應含盤或手數時亦維持原值
- **預期 Red**：第 3 欄新增一手
- **需求依據**：FR-005、US1-5

#### BE-16 越界欄遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止越界欄的輸入被當成合法落子
- **前置條件**：Fixture「紅先空盤」；時間保持 T0
- **輸入**：小明 O11/G/1/0、O12/G/1/8
- **觀測通道**：HTTP 回應、獨立資料連線的首次唯讀 `savedGame(roomId)`
- **預期輸出**：400 INVALID_COLUMN，首讀保存狀態無新棋步
- **必須不變**：原棋步與結果；回應含盤或手數時亦維持原值
- **預期 Red**：越界請求仍加一手
- **需求依據**：FR-005、US1-5

#### BE-17 同一手同時提交只生效一次

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止同一操作重疊執行兩次
- **前置條件**：Fixture「紅先空盤」
- **輸入**：小明同時對兩個在途請求使用同一 Bearer 及 O11/G/1/7，並行送出；兩者完成後立即唯讀
- **觀測通道**：兩個 HTTP 回應及 獨立資料連線的首次唯讀 `savedGame(roomId)`
- **預期輸出**：皆 200 且收據相同；唯一已保存棋步 (1,7)，當前只換至 H、手數等於 1
- **必須不變**：原棋局 G
- **預期 Red**：讀到兩筆棋步或其中一份回應不是原收據
- **需求依據**：FR-005、FR-016、SC-003

#### BE-18 不同 ID 不能再次確認同一手

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止舊回合換操作識別後仍成功
- **前置條件**：Fixture「紅先空盤」
- **輸入**：小明同時送 O11/G/1/1、O12/G/1/2，兩次均在途
- **觀測通道**：兩個回應及 獨立資料連線的首次唯讀 `savedGame(roomId)`
- **預期輸出**：恰好一個 200；另一個遭拒；已保存一手且欄等於成功收據
- **必須不變**：原棋局 G
- **預期 Red**：兩個操作皆成功且第二個改掉首手欄
- **需求依據**：FR-005、FR-016

#### BE-19 橫連四後終局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止橫連四未產生應有終局
- **前置條件**：Fixture「紅先空盤」；按棋譜表的「橫連四」用交替身分送前 6 手，皆確認成功且未裁定
- **輸入**：最後一手 O17/G/7/4，由小明送出
- **觀測通道**：落子回應與 獨立資料連線的首次唯讀 `savedGame(roomId)`
- **預期輸出**：200，room.status=finished、game.result=connect_four、winnerMemberId=M、moveCount=7，currentMemberId 與 turnNumber 均 null；保存結果及勝方相同
- **必須不變**：前置棋步與原棋局 G
- **預期 Red**：最後一手存成 in_progress
- **需求依據**：FR-006、US1-6

#### BE-20 左下至右上後終局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止左下至右上未產生應有終局
- **前置條件**：Fixture「紅先空盤」；按棋譜表的「左下至右上」用交替身分送前 14 手，皆確認成功且未裁定
- **輸入**：最後一手 O25/G/15/6，由小明送出
- **觀測通道**：落子回應與 獨立資料連線的首次唯讀 `savedGame(roomId)`
- **預期輸出**：200，room.status=finished、game.result=connect_four、winnerMemberId=M、moveCount=15，currentMemberId 與 turnNumber 均 null；保存結果及勝方相同
- **必須不變**：前置棋步與原棋局 G
- **預期 Red**：最後一手存成 in_progress
- **需求依據**：FR-006、US1-6

#### BE-21 左上至右下後終局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止左上至右下未產生應有終局
- **前置條件**：Fixture「紅先空盤」；按棋譜表的「左上至右下」用交替身分送前 14 手，皆確認成功且未裁定
- **輸入**：最後一手 O25/G/15/3，由小明送出
- **觀測通道**：落子回應與 獨立資料連線的首次唯讀 `savedGame(roomId)`
- **預期輸出**：200，room.status=finished、game.result=connect_four、winnerMemberId=M、moveCount=15，currentMemberId 與 turnNumber 均 null；保存結果及勝方相同
- **必須不變**：前置棋步與原棋局 G
- **預期 Red**：最後一手存成 in_progress
- **需求依據**：FR-006、US1-6

#### BE-22 直連四後終局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止直連四未產生應有終局
- **前置條件**：Fixture「紅先空盤」；按棋譜表的「直連四」用交替身分送前 6 手，皆確認成功且未裁定
- **輸入**：最後一手 O17/G/7/1，由小明送出
- **觀測通道**：落子回應與 獨立資料連線的首次唯讀 `savedGame(roomId)`
- **預期輸出**：200，room.status=finished、game.result=connect_four、winnerMemberId=M、moveCount=7，currentMemberId 與 turnNumber 均 null；保存結果及勝方相同
- **必須不變**：前置棋步與原棋局 G
- **預期 Red**：最後一手存成 in_progress
- **需求依據**：FR-006、US1-6

#### BE-23 滿盤和局後終局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿盤和局未產生應有終局
- **前置條件**：Fixture「紅先空盤」；按棋譜表的「滿盤和局」用交替身分送前 41 手，皆確認成功且未裁定
- **輸入**：最後一手 O52/G/42/6，由小華送出
- **觀測通道**：落子回應與 獨立資料連線的首次唯讀 `savedGame(roomId)`
- **預期輸出**：200，room.status=finished、game.result=draw、winnerMemberId=null、moveCount=42，currentMemberId 與 turnNumber 均 null；保存結果及勝方相同
- **必須不變**：前置棋步與原棋局 G
- **預期 Red**：最後一手結果為 connect_four
- **需求依據**：FR-006、US1-6

#### BE-24 滿盤連四後終局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿盤連四未產生應有終局
- **前置條件**：Fixture「紅先空盤」；按棋譜表的「滿盤連四」用交替身分送前 41 手，皆確認成功且未裁定
- **輸入**：最後一手 O52/G/42/3，由小華送出
- **觀測通道**：落子回應與 獨立資料連線的首次唯讀 `savedGame(roomId)`
- **預期輸出**：200，room.status=finished、game.result=connect_four、winnerMemberId=H、moveCount=42，currentMemberId 與 turnNumber 均 null；保存結果及勝方相同
- **必須不變**：前置棋步與原棋局 G
- **預期 Red**：最後一手結果為 draw
- **需求依據**：FR-006、US1-6

#### BE-25 終局後拒絕另下一手

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止已確認終局被下一手改寫
- **前置條件**：Fixture「七手直連四」
- **輸入**：小華送 O18/G/8/2
- **觀測通道**：HTTP 回應與 獨立資料連線的首次唯讀 `savedGame(roomId)`
- **預期輸出**：409 GAME_FINISHED
- **必須不變**：七手盤、結果 connect_four、勝方 M
- **預期 Red**：出現第 8 手
- **需求依據**：FR-005、FR-016、US1-5

#### BE-26 房外不能操作已知房間

- **類型**：TDD Slice
- **介面／seam**：B1、B2、B3／`POST /api/online/rooms/{roomId}/ready`、`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止房外訪客使用已知房間識別執行座位操作
- **前置條件**：Fixture「雙席等候」（準備）與各自獨立的「紅先空盤」（落子、離開）
- **輸入**：小美分別以 O06 準備、O11/G/1/1 落子、O06 離開，各組另建房
- **觀測通道**：HTTP 回應及唯讀 members(R)、savedGame(R)
- **預期輸出**：均 403 ROOM_FORBIDDEN，回應無 room
- **必須不變**：兩席、原準備、原棋步及結果
- **預期 Red**：房外請求取得 200 或改變原席
- **需求依據**：FR-016

#### BE-27 同步回讀棋局並保存最後在線

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止原身分同步讀回舊棋步或未保存在線
- **前置條件**：Fixture「紅先一手」；將時鐘推至 T0+1 秒
- **輸入**：小華以原憑證同步
- **觀測通道**：HTTP 回應及 獨立資料連線的首次唯讀 `members(roomId)`
- **預期輸出**：200、youMemberId=H、原房 R、棋局 G、手數 1、currentMemberId=H，H 最後在線保存為 T0+1 秒
- **必須不變**：明最後在線 T0 及原棋步
- **預期 Red**：回空盤或 H 的最後在線仍為 T0
- **需求依據**：FR-004、FR-010、FR-015

#### FE-01 雙頁從建房到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／線上模式、房間等候、棋盤
- **意圖**：防止兩頁不能共用一局完成指定七手對局
- **前置條件**：環境段「雙頁」及「時間與首手」
- **輸入**：
  1. 小明在「線上雙人」輸入暱稱「小明」，按「建立房間」。
  2. 小華以另一頁輸入暱稱「小華」與小明頁的房碼，按「加入房間」。
  3. 兩頁各按「準備」，小華重送同次準備。
  4. 自小明起，雙方交替點欄 1、2、1、2、1、2、1；每一手由送出頁確認成功起算並觀測對手畫面。
- **觀測通道**：兩頁顯示、公開 HTTP 落子確認及同一計時來源
- **預期輸出**：
  1. 顯示非空房碼、一席小明及「等待朋友加入」。
  2. 兩頁顯示同一房碼與小明、小華各自席位。
  3. 兩頁只有同一局空盤，明見「輪到你了」、華見「等待對手落子」。
  4. 前六手對手頁各在 2 秒內顯示該棋子與新回合。非當前席的欄均停用。第七手對手頁在 2 秒內見第 7 手與終局鎖盤；兩頁顯示「小明獲勝」，紅棋在第 1 欄直連四。
- **必須不變**：兩席與房碼自加入後保持不變
- **預期 Red**：最終小華頁仍顯示第 6 手及「等待對手落子」
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 延後舊快照不能回退棋盤

- **類型**：TDD Slice
- **介面／seam**：F2／使用者棋盤收到同步回應
- **意圖**：防止先顯示新盤再退回舊盤
- **前置條件**：Fixture「雙頁開局」；環境段「回應順序」
- **輸入**：在小華頁保留真實空盤同步回應；讓小明確認第 1 欄，交付較新 revision 並確認已顯示，再交付先前同房的空盤回應
- **觀測通道**：小華頁連續兩次交付與後續完成呈現的棋盤、手數、回合
- **預期輸出**：完成交付舊回應後仍顯示一手、(1,1) 紅棋及「輪到你了」
- **必須不變**：交付舊回應前已顯示的一手、紅棋及回合
- **預期 Red**：顯示回到空盤與「等待對手落子」
- **需求依據**：FR-004、US1-4

#### FE-03 房滿與舊房碼提示

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止加入被拒時未向訪客說明原因
- **前置條件**：Fixture「雙席等候」及獨立的「單席」；第二房以 O06 離房關閉
- **輸入**：小美在獨立頁輸入「小美」，分別用滿房碼及已關碼按「加入房間」
- **觀測通道**：小美頁入房表單
- **預期輸出**：分別顯示「房間已滿」與「找不到房間，或房碼已失效」
- **必須不變**：仍停留入房表單
- **預期 Red**：拒絕後只顯示「正在連線…」
- **需求依據**：FR-002、FR-007、US1-2

#### FE-04 既有模式仍能落子

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單及本機棋盤
- **意圖**：防止線上入口加入後既有模式無法玩
- **前置條件**：環境段「雙頁」
- **輸入**：從首頁選「同機雙人」在欄 1、2 各落一手；由首頁另選「人機對戰」在欄 1 落一手，觀察電腦回應
- **觀測通道**：棋盤與玩家座位
- **預期輸出**：同機顯示紅黃各一顆並輪替；人機顯示玩家與電腦各一顆，電腦走棋期間欄停用
- **必須不變**：第一手位置在各模式的第二手之後保持
- **預期 Red**：人機只有玩家一顆棋，電腦未落子
- **需求依據**：FR-017、US1-8

#### FE-05 線上棋盤使用指定色彩與字體

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上頁公開畫面
- **意圖**：防止線上對局未呈現指定桌遊樣式
- **前置條件**：Fixture「雙頁開局」
- **輸入**：小明點第 1 欄，小華點第 2 欄，讀取背景、紅黃棋樣式、字體與棋盤操作
- **觀測通道**：兩頁可見棋盤、公開計算樣式與可聚焦控制項
- **預期輸出**：背景 #0B1630、紅棋 #F76472、黃棋 #FFD15C；字體串為 system-ui, -apple-system, BlinkMacSystemFont, sans-serif；可行棋者可聚焦空欄
- **必須不變**：雙方暱稱及原席色
- **預期 Red**：背景呈白色且字體使用 serif
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局

#### DB-04 定時檢查先裁定在線對手勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`assessRooms(Clock)`
- **意圖**：防止定時檢查先裁定在線對手勝的保存狀態不符期限規則
- **前置條件**：Fixture「期限棋局」；令 M 最後確認為 T0+0 秒、H 為 T0+26 秒，關閉啟動房間的 HTTP context。以首次唯讀確認尚無終局，之後將時鐘推至 T0+30 秒
- **輸入**：assessRooms(Clock) 完成後立即唯讀觀測，不送任何其他命令
- **觀測通道**：獨立資料連線的首次唯讀 `savedGame(roomId)`、獨立資料連線的首次唯讀 `members(roomId)`，以及同步公開回傳（適用時）
- **預期輸出**：新連線回讀已提交 result=timeout、winner=H。兩席最後在線皆保留原值。
- **必須不變**：原棋局識別及唯一棋步 (1,1)，另一席未由本次同步報到
- **預期 Red**：首次可觀測錯誤值為 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-05 定時檢查雙方到期作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`assessRooms(Clock)`
- **意圖**：防止定時檢查雙方到期作廢的保存狀態不符期限規則
- **前置條件**：Fixture「期限棋局」；令 M 最後確認為 T0+0 秒、H 為 T0+0 秒，關閉啟動房間的 HTTP context。以首次唯讀確認尚無終局，之後將時鐘推至 T0+30 秒
- **輸入**：assessRooms(Clock) 完成後立即唯讀觀測，不送任何其他命令
- **觀測通道**：獨立資料連線的首次唯讀 `savedGame(roomId)`、獨立資料連線的首次唯讀 `members(roomId)`，以及同步公開回傳（適用時）
- **預期輸出**：新連線回讀已提交 result=void、winner=null。兩席最後在線皆保留原值。
- **必須不變**：原棋局識別及唯一棋步 (1,1)，另一席未由本次同步報到
- **預期 Red**：首次可觀測錯誤值為 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-06 定時檢查的一席暫離不先判勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`assessRooms(Clock)`
- **意圖**：防止定時檢查的一席暫離不先判勝的保存狀態不符期限規則
- **前置條件**：Fixture「期限棋局」；令 M 最後確認為 T0+0 秒、H 為 T0+20 秒，關閉啟動房間的 HTTP context。以首次唯讀確認尚無終局，之後將時鐘推至 T0+30 秒
- **輸入**：assessRooms(Clock) 完成後立即唯讀觀測，不送任何其他命令
- **觀測通道**：獨立資料連線的首次唯讀 `savedGame(roomId)`、獨立資料連線的首次唯讀 `members(roomId)`，以及同步公開回傳（適用時）
- **預期輸出**：新連線回讀已提交 result=in_progress、winner=null。兩席最後在線皆保留原值。
- **必須不變**：原棋局識別及唯一棋步 (1,1)，另一席未由本次同步報到
- **預期 Red**：首次可觀測錯誤值為 timeout
- **需求依據**：FR-010、FR-015、US2-4

#### DB-07 同步返回未達門檻時續期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`sync(roomId, tokenHash, Clock)`
- **意圖**：防止同步返回未達門檻時續期的保存狀態不符期限規則
- **前置條件**：Fixture「期限棋局」；令 M 最後確認為 T0+0 秒、H 為 T0+26 秒，關閉啟動房間的 HTTP context。以首次唯讀確認尚無終局，之後將時鐘推至 T0+29.999999 秒
- **輸入**：sync(R, HM, Clock) 完成後立即唯讀觀測，不送任何其他命令
- **觀測通道**：獨立資料連線的首次唯讀 `savedGame(roomId)`、獨立資料連線的首次唯讀 `members(roomId)`，以及同步公開回傳（適用時）
- **預期輸出**：新連線回讀已提交 result=in_progress、winner=null。最後在線變化為 M → T0+29.999999 秒。同步公開回傳之房間狀態為 playing。
- **必須不變**：原棋局識別及唯一棋步 (1,1)，另一席未由本次同步報到
- **預期 Red**：首次可觀測錯誤值為 M 仍為 T0
- **需求依據**：FR-010、FR-015、US2-3

#### DB-08 逾期者同步先裁定且不續期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`sync(roomId, tokenHash, Clock)`
- **意圖**：防止逾期者同步先裁定且不續期的保存狀態不符期限規則
- **前置條件**：Fixture「期限棋局」；令 M 最後確認為 T0+0 秒、H 為 T0+26 秒，關閉啟動房間的 HTTP context。以首次唯讀確認尚無終局，之後將時鐘推至 T0+30 秒
- **輸入**：sync(R, HM, Clock) 完成後立即唯讀觀測，不送任何其他命令
- **觀測通道**：獨立資料連線的首次唯讀 `savedGame(roomId)`、獨立資料連線的首次唯讀 `members(roomId)`，以及同步公開回傳（適用時）
- **預期輸出**：新連線回讀已提交 result=timeout、winner=H。兩席最後在線皆保留原值。同步公開回傳之房間狀態為 finished。
- **必須不變**：原棋局識別及唯一棋步 (1,1)，另一席未由本次同步報到
- **預期 Red**：首次可觀測錯誤值為 in_progress 或 M 被續期
- **需求依據**：FR-010、FR-015、US2-4

#### DB-09 逾期者同步等待仍可返回的暫離席

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`sync(roomId, tokenHash, Clock)`
- **意圖**：防止逾期者同步等待仍可返回的暫離席的保存狀態不符期限規則
- **前置條件**：Fixture「期限棋局」；令 M 最後確認為 T0+0 秒、H 為 T0+20 秒，關閉啟動房間的 HTTP context。以首次唯讀確認尚無終局，之後將時鐘推至 T0+30 秒
- **輸入**：sync(R, HM, Clock) 完成後立即唯讀觀測，不送任何其他命令
- **觀測通道**：獨立資料連線的首次唯讀 `savedGame(roomId)`、獨立資料連線的首次唯讀 `members(roomId)`，以及同步公開回傳（適用時）
- **預期輸出**：新連線回讀已提交 result=in_progress、winner=null。兩席最後在線皆保留原值。同步公開回傳之房間狀態為 paused。
- **必須不變**：原棋局識別及唯一棋步 (1,1)，另一席未由本次同步報到
- **預期 Red**：首次可觀測錯誤值為 timeout 或 M 被續期
- **需求依據**：FR-010、FR-015、US2-4

#### DB-10 尚可返回的暫離席同步後獲勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`sync(roomId, tokenHash, Clock)`
- **意圖**：防止尚可返回的暫離席同步後獲勝的保存狀態不符期限規則
- **前置條件**：Fixture「期限棋局」；令 M 最後確認為 T0+0 秒、H 為 T0+20 秒，關閉啟動房間的 HTTP context。以首次唯讀確認尚無終局，之後將時鐘推至 T0+30 秒
- **輸入**：sync(R, HH, Clock) 完成後立即唯讀觀測，不送任何其他命令
- **觀測通道**：獨立資料連線的首次唯讀 `savedGame(roomId)`、獨立資料連線的首次唯讀 `members(roomId)`，以及同步公開回傳（適用時）
- **預期輸出**：新連線回讀已提交 result=timeout、winner=H。最後在線變化為 H 更新至 T0+30 秒，M 不變。同步公開回傳之房間狀態為 finished。
- **必須不變**：原棋局識別及唯一棋步 (1,1)，另一席未由本次同步報到
- **預期 Red**：首次可觀測錯誤值為 in_progress 或 M 被續期
- **需求依據**：FR-010、FR-015、US2-4

#### DB-11 雙方到期的第一次同步即作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`sync(roomId, tokenHash, Clock)`
- **意圖**：防止雙方到期的第一次同步即作廢的保存狀態不符期限規則
- **前置條件**：Fixture「期限棋局」；令 M 最後確認為 T0+0 秒、H 為 T0+0 秒，關閉啟動房間的 HTTP context。以首次唯讀確認尚無終局，之後將時鐘推至 T0+30 秒
- **輸入**：sync(R, HM, Clock) 完成後立即唯讀觀測，不送任何其他命令
- **觀測通道**：獨立資料連線的首次唯讀 `savedGame(roomId)`、獨立資料連線的首次唯讀 `members(roomId)`，以及同步公開回傳（適用時）
- **預期輸出**：新連線回讀已提交 result=void、winner=null。兩席最後在線皆保留原值。同步公開回傳之房間狀態為 finished。
- **必須不變**：原棋局識別及唯一棋步 (1,1)，另一席未由本次同步報到
- **預期 Red**：首次可觀測錯誤值為 in_progress 或 M 被續期
- **需求依據**：FR-010、FR-015、US2-4

#### DB-12 到期席先行棋的裁定提交

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`play`
- **意圖**：防止到期席先行棋把期限結果漏存或寫成另一種結果
- **前置條件**：Fixture「紅先空盤」並以開局確認兩席的最後在線時間；安排明最後在線 T0、華 T0+26 秒，關閉 HTTP context。時鐘推進前以 savedGame(R) 確認 in_progress；推至 T0+30 秒後沒有其他命令
- **輸入**：play(R, HM, O18, Q18, G, 1, 2, T0+30秒)，返回或拒絕後立即以新連線唯讀
- **觀測通道**：獨立資料連線的首次唯讀 `savedGame(roomId)`、獨立資料連線的首次唯讀 `members(roomId)`；公開命令回傳／拒絕
- **預期輸出**：命令結果為「逾期拒絕」，首讀 result=timeout、winner=H；拒絕者未釋位。
- **必須不變**：原棋步序列不增加，仍有席位的成員最後在線時間不變
- **預期 Red**：首讀 result=in_progress，違反此時點應有結果
- **需求依據**：FR-010、FR-016、FR-005

#### DB-13 在線席先行棋的裁定提交

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`play`
- **意圖**：防止在線席先行棋把期限結果漏存或寫成另一種結果
- **前置條件**：Fixture「期限棋局」；安排明最後在線 T0、華 T0+26 秒，關閉 HTTP context。時鐘推進前以 savedGame(R) 確認 in_progress；推至 T0+30 秒後沒有其他命令
- **輸入**：play(R, HH, O18, Q18, G, 2, 2, T0+30秒)，返回或拒絕後立即以新連線唯讀
- **觀測通道**：獨立資料連線的首次唯讀 `savedGame(roomId)`、獨立資料連線的首次唯讀 `members(roomId)`；公開命令回傳／拒絕
- **預期輸出**：命令結果為「已終局拒絕」，首讀 result=timeout、winner=H；拒絕者未釋位。
- **必須不變**：原棋步序列不增加，仍有席位的成員最後在線時間不變
- **預期 Red**：首讀 result=in_progress，違反此時點應有結果
- **需求依據**：FR-010、FR-016、FR-005

#### DB-14 到期席在另一席暫離時行棋的裁定提交

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`play`
- **意圖**：防止到期席在另一席暫離時行棋把期限結果漏存或寫成另一種結果
- **前置條件**：Fixture「紅先空盤」並以開局確認兩席的最後在線時間；安排明最後在線 T0、華 T0+20 秒，關閉 HTTP context。時鐘推進前以 savedGame(R) 確認 in_progress；推至 T0+30 秒後沒有其他命令
- **輸入**：play(R, HM, O18, Q18, G, 1, 2, T0+30秒)，返回或拒絕後立即以新連線唯讀
- **觀測通道**：獨立資料連線的首次唯讀 `savedGame(roomId)`、獨立資料連線的首次唯讀 `members(roomId)`；公開命令回傳／拒絕
- **預期輸出**：命令結果為「逾期拒絕」，首讀 result=in_progress、winner=null；拒絕者未釋位。
- **必須不變**：原棋步序列不增加，仍有席位的成員最後在線時間不變
- **預期 Red**：首讀 result=timeout，違反此時點應有結果
- **需求依據**：FR-010、FR-016、FR-005

#### DB-15 可返回的暫離席在另一席到期時行棋的裁定提交

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`play`
- **意圖**：防止可返回的暫離席在另一席到期時行棋把期限結果漏存或寫成另一種結果
- **前置條件**：Fixture「期限棋局」；安排明最後在線 T0、華 T0+20 秒，關閉 HTTP context。時鐘推進前以 savedGame(R) 確認 in_progress；推至 T0+30 秒後沒有其他命令
- **輸入**：play(R, HH, O18, Q18, G, 2, 2, T0+30秒)，返回或拒絕後立即以新連線唯讀
- **觀測通道**：獨立資料連線的首次唯讀 `savedGame(roomId)`、獨立資料連線的首次唯讀 `members(roomId)`；公開命令回傳／拒絕
- **預期輸出**：命令結果為「暫停拒絕」，首讀 result=in_progress、winner=null；拒絕者未釋位。
- **必須不變**：原棋步序列不增加，仍有席位的成員最後在線時間不變
- **預期 Red**：首讀 result=timeout，違反此時點應有結果
- **需求依據**：FR-010、FR-016、FR-005

#### DB-16 兩席到期後行棋的裁定提交

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`play`
- **意圖**：防止兩席到期後行棋把期限結果漏存或寫成另一種結果
- **前置條件**：Fixture「紅先空盤」並以開局確認兩席的最後在線時間；安排明最後在線 T0、華 T0+0 秒，關閉 HTTP context。時鐘推進前以 savedGame(R) 確認 in_progress；推至 T0+30 秒後沒有其他命令
- **輸入**：play(R, HM, O18, Q18, G, 1, 2, T0+30秒)，返回或拒絕後立即以新連線唯讀
- **觀測通道**：獨立資料連線的首次唯讀 `savedGame(roomId)`、獨立資料連線的首次唯讀 `members(roomId)`；公開命令回傳／拒絕
- **預期輸出**：命令結果為「逾期拒絕」，首讀 result=void、winner=null；拒絕者未釋位。
- **必須不變**：原棋步序列不增加，仍有席位的成員最後在線時間不變
- **預期 Red**：首讀 result=in_progress，違反此時點應有結果
- **需求依據**：FR-010、FR-016、FR-005

#### DB-17 到期席先離房的裁定提交

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`leave`
- **意圖**：防止到期席先離房把期限結果漏存或寫成另一種結果
- **前置條件**：Fixture「期限棋局」；安排明最後在線 T0、華 T0+26 秒，關閉 HTTP context。時鐘推進前以 savedGame(R) 確認 in_progress；推至 T0+30 秒後沒有其他命令
- **輸入**：leave(R, HM, O18, Q18, Clock)，返回或拒絕後立即以新連線唯讀
- **觀測通道**：獨立資料連線的首次唯讀 `savedGame(roomId)`、獨立資料連線的首次唯讀 `members(roomId)`；公開命令回傳／拒絕
- **預期輸出**：命令結果為「逾期拒絕」，首讀 result=timeout、winner=H；拒絕者未釋位。
- **必須不變**：原棋步序列不增加，仍有席位的成員最後在線時間不變
- **預期 Red**：首讀 result=in_progress，違反此時點應有結果
- **需求依據**：FR-010、FR-016

#### DB-18 在線席先離房的裁定提交

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`leave`
- **意圖**：防止在線席先離房把期限結果漏存或寫成另一種結果
- **前置條件**：Fixture「期限棋局」；安排明最後在線 T0、華 T0+26 秒，關閉 HTTP context。時鐘推進前以 savedGame(R) 確認 in_progress；推至 T0+30 秒後沒有其他命令
- **輸入**：leave(R, HH, O18, Q18, Clock)，返回或拒絕後立即以新連線唯讀
- **觀測通道**：獨立資料連線的首次唯讀 `savedGame(roomId)`、獨立資料連線的首次唯讀 `members(roomId)`；公開命令回傳／拒絕
- **預期輸出**：命令結果為「合法離房」，首讀 result=timeout、winner=H；發起人已釋位。
- **必須不變**：原棋步序列不增加，仍有席位的成員最後在線時間不變
- **預期 Red**：首讀 result=in_progress，違反此時點應有結果
- **需求依據**：FR-010、FR-016

#### DB-19 到期席在另一席暫離時離房的裁定提交

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`leave`
- **意圖**：防止到期席在另一席暫離時離房把期限結果漏存或寫成另一種結果
- **前置條件**：Fixture「期限棋局」；安排明最後在線 T0、華 T0+20 秒，關閉 HTTP context。時鐘推進前以 savedGame(R) 確認 in_progress；推至 T0+30 秒後沒有其他命令
- **輸入**：leave(R, HM, O18, Q18, Clock)，返回或拒絕後立即以新連線唯讀
- **觀測通道**：獨立資料連線的首次唯讀 `savedGame(roomId)`、獨立資料連線的首次唯讀 `members(roomId)`；公開命令回傳／拒絕
- **預期輸出**：命令結果為「逾期拒絕」，首讀 result=in_progress、winner=null；拒絕者未釋位。
- **必須不變**：原棋步序列不增加，仍有席位的成員最後在線時間不變
- **預期 Red**：首讀 result=timeout，違反此時點應有結果
- **需求依據**：FR-010、FR-016

#### DB-20 可返回的暫離席在另一席到期時離房的裁定提交

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`leave`
- **意圖**：防止可返回的暫離席在另一席到期時離房把期限結果漏存或寫成另一種結果
- **前置條件**：Fixture「期限棋局」；安排明最後在線 T0、華 T0+20 秒，關閉 HTTP context。時鐘推進前以 savedGame(R) 確認 in_progress；推至 T0+30 秒後沒有其他命令
- **輸入**：leave(R, HH, O18, Q18, Clock)，返回或拒絕後立即以新連線唯讀
- **觀測通道**：獨立資料連線的首次唯讀 `savedGame(roomId)`、獨立資料連線的首次唯讀 `members(roomId)`；公開命令回傳／拒絕
- **預期輸出**：命令結果為「認輸並離房」，首讀 result=resignation、winner=M；發起人已釋位。
- **必須不變**：原棋步序列不增加，仍有席位的成員最後在線時間不變
- **預期 Red**：首讀 result=in_progress，違反此時點應有結果
- **需求依據**：FR-010、FR-016、FR-008

#### DB-21 兩席到期後離房的裁定提交

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`leave`
- **意圖**：防止兩席到期後離房把期限結果漏存或寫成另一種結果
- **前置條件**：Fixture「期限棋局」；安排明最後在線 T0、華 T0+0 秒，關閉 HTTP context。時鐘推進前以 savedGame(R) 確認 in_progress；推至 T0+30 秒後沒有其他命令
- **輸入**：leave(R, HM, O18, Q18, Clock)，返回或拒絕後立即以新連線唯讀
- **觀測通道**：獨立資料連線的首次唯讀 `savedGame(roomId)`、獨立資料連線的首次唯讀 `members(roomId)`；公開命令回傳／拒絕
- **預期輸出**：命令結果為「逾期拒絕」，首讀 result=void、winner=null；拒絕者未釋位。
- **必須不變**：原棋步序列不增加，仍有席位的成員最後在線時間不變
- **預期 Red**：首讀 result=in_progress，違反此時點應有結果
- **需求依據**：FR-010、FR-016

#### BE-28 初次同步確認兩席時間

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止原身分同步未保存在線確認
- **前置條件**：Fixture「紅先一手」；將小華時鐘推至 T0+1 秒
- **輸入**：小華以原 Bearer 發出無 body 的 sync
- **觀測通道**：HTTP 回應與 獨立資料連線的首次唯讀 `members(roomId)`
- **預期輸出**：200、youMemberId=H、canAct=true，保存 H 最後在線 T0+1 秒
- **必須不變**：M 最後在線仍 T0，原盤及原回合
- **預期 Red**：H 最後在線讀到 T0
- **需求依據**：FR-010、FR-011

#### BE-29 暫離門檻前仍能落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止未達五秒就停棋
- **前置條件**：Fixture「期限棋局」；明最後在線 T0、華在 T0+4 秒報到，時鐘 T0+4.999999 秒
- **輸入**：當前玩家小華送 O12/G/2/2
- **觀測通道**：HTTP 回應與 獨立資料連線的首次唯讀 `savedGame(roomId)`
- **預期輸出**：200；增加華在第 2 欄的第 2 手
- **必須不變**：明的第 1 手
- **預期 Red**：409 GAME_PAUSED
- **需求依據**：FR-005、FR-009

#### BE-30 五秒起在線當前席落子被暫停

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止在線席在對手暫離後繼續落子
- **前置條件**：Fixture「期限棋局」；明最後在線 T0、小華 T0+4 秒已同步；時鐘 T0+5 秒
- **輸入**：當前玩家小華送 O12/G/2/2；第一次唯讀完成後由小華讀 sync 取畫面快照
- **觀測通道**：HTTP 回應，先 獨立資料連線的首次唯讀 `savedGame(roomId)` 與 獨立資料連線的首次唯讀 `members(roomId)`，再取 sync 快照
- **預期輸出**：409 GAME_PAUSED；sync 回 room.status=paused，明 presence=away 且讀回一手
- **必須不變**：拒絕後首讀：原棋步、結果 in_progress，M/H 最後在線皆未被落子更新
- **預期 Red**：回應 200 且新增第 2 手
- **需求依據**：FR-009、FR-010、US2-2

#### BE-31 合資格席確認離房判認輸

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止主動離房未留下對手勝局
- **前置條件**：Fixture「紅先一手」；時間 T0，兩席在線
- **輸入**：小明以 O18 離房，第一次唯讀後以同憑證重送 O18，再由小華同步
- **觀測通道**：HTTP 回應、獨立資料連線的首次唯讀 `savedGame(roomId)`、小華的 sync
- **預期輸出**：200，首次保存 result=resignation、winner=H；重送回原收據且 room=null，小華同步 finished
- **必須不變**：原棋步 (1,1) 與棋局 G
- **預期 Red**：讀到 in_progress 而且小華頁尚可行棋
- **需求依據**：FR-008、FR-015、FR-016、US2-1

#### BE-32 暫離中的合資格席離開仍判認輸

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止暫停中的離房被擱置至重連期限
- **前置條件**：Fixture「期限棋局」；小明最後在線 T0、小華 T0+4 秒報到，時鐘 T0+5 秒；小華先同步確認 status=paused，不替明報到
- **輸入**：小明以尚在期限內的原憑證傳 `{operationId: O18}` 離房
- **觀測通道**：離房 HTTP 回應、獨立資料連線的首次唯讀 `savedGame(roomId)` 和 獨立資料連線的首次唯讀 `members(roomId)`
- **預期輸出**：200；首讀 result=resignation、winner=H，小明的有效席位已釋出
- **必須不變**：棋盤、唯一棋步與棋局 G
- **預期 Red**：首讀仍 in_progress，且原席尚在
- **需求依據**：FR-008、FR-010、US2-1

#### BE-33 終局之後離開與時間推進不可改判

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止較晚離房或逾時覆寫已確認勝方
- **前置條件**：Fixture「七手直連四」
- **輸入**：T0+30 秒後小華送 O18 離房請求，首次唯讀後由小明同步
- **觀測通道**：HTTP 結果及 獨立資料連線的首次唯讀 `savedGame(roomId)`
- **預期輸出**：保存與小明同步結果皆 connect_four，勝方 M，棋局 finished
- **必須不變**：七手棋步與原結果、勝方
- **預期 Red**：後續變成 timeout、void 或 resignation
- **需求依據**：FR-006、FR-010、FR-016

#### BE-34 同步期限於 30 秒、華最後在線 26 秒、請求席 M

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止同步對原座位套用錯誤的期限結果
- **前置條件**：Fixture「期限棋局」；明最後在線 T0，華 T0+26 秒，時鐘 T0+30 秒
- **輸入**：M 以原 Bearer 發送無 body 的 sync
- **觀測通道**：HTTP 回應及緊接的 獨立資料連線的首次唯讀 `members(roomId)`、獨立資料連線的首次唯讀 `savedGame(roomId)`
- **預期輸出**：200，status=finished，game.result=timeout，canAct=false，勝方 H；過期的 M 不續期，H 只有在自己返回時才更新
- **必須不變**：原房原席與原棋步
- **預期 Red**：sync 回 playing 且替已到期 M 更新在線時間
- **需求依據**：FR-010、FR-015、US2-4

#### BE-35 同步期限於 30 秒、華最後在線 20 秒、請求席 M

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止同步對原座位套用錯誤的期限結果
- **前置條件**：Fixture「期限棋局」；明最後在線 T0，華 T0+20 秒，時鐘 T0+30 秒
- **輸入**：M 以原 Bearer 發送無 body 的 sync
- **觀測通道**：HTTP 回應及緊接的 獨立資料連線的首次唯讀 `members(roomId)`、獨立資料連線的首次唯讀 `savedGame(roomId)`
- **預期輸出**：200，status=paused，game.result=in_progress，canAct=false，勝方 null；過期的 M 不續期，H 只有在自己返回時才更新
- **必須不變**：原房原席與原棋步
- **預期 Red**：sync 回 playing 且替已到期 M 更新在線時間
- **需求依據**：FR-010、FR-015、US2-4

#### BE-36 同步期限於 30 秒、華最後在線 20 秒、請求席 H

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止同步對原座位套用錯誤的期限結果
- **前置條件**：Fixture「期限棋局」；明最後在線 T0，華 T0+20 秒，時鐘 T0+30 秒
- **輸入**：H 以原 Bearer 發送無 body 的 sync
- **觀測通道**：HTTP 回應及緊接的 獨立資料連線的首次唯讀 `members(roomId)`、獨立資料連線的首次唯讀 `savedGame(roomId)`
- **預期輸出**：200，status=finished，game.result=timeout，canAct=true，勝方 H；過期的 M 不續期，H 只有在自己返回時才更新
- **必須不變**：原房原席與原棋步
- **預期 Red**：sync 回 playing 且替已到期 M 更新在線時間
- **需求依據**：FR-010、FR-015、US2-4

#### BE-37 同步期限於 30 秒、華最後在線 0 秒、請求席 M

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止同步對原座位套用錯誤的期限結果
- **前置條件**：Fixture「期限棋局」；明最後在線 T0，華 T0+0 秒，時鐘 T0+30 秒
- **輸入**：M 以原 Bearer 發送無 body 的 sync
- **觀測通道**：HTTP 回應及緊接的 獨立資料連線的首次唯讀 `members(roomId)`、獨立資料連線的首次唯讀 `savedGame(roomId)`
- **預期輸出**：200，status=finished，game.result=void，canAct=false，勝方 null；過期的 M 不續期，H 只有在自己返回時才更新
- **必須不變**：原房原席與原棋步
- **預期 Red**：sync 回 playing 且替已到期 M 更新在線時間
- **需求依據**：FR-010、FR-015、US2-4

#### BE-38 同步期限於 30.000001 秒、華最後在線 26 秒、請求席 M

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止同步對原座位套用錯誤的期限結果
- **前置條件**：Fixture「期限棋局」；明最後在線 T0，華 T0+26 秒，時鐘 T0+30.000001 秒
- **輸入**：M 以原 Bearer 發送無 body 的 sync
- **觀測通道**：HTTP 回應及緊接的 獨立資料連線的首次唯讀 `members(roomId)`、獨立資料連線的首次唯讀 `savedGame(roomId)`
- **預期輸出**：200，status=finished，game.result=timeout，canAct=false，勝方 H；過期的 M 不續期，H 只有在自己返回時才更新
- **必須不變**：原房原席與原棋步
- **預期 Red**：sync 回 playing 且替已到期 M 更新在線時間
- **需求依據**：FR-010、FR-015、US2-4

#### BE-39 M 在華最後在線 +26 秒時嘗試落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止期限與落子競合時對原身分確認錯誤結果
- **前置條件**：Fixture 「紅先空盤」且先於 T0 以 sync 確認兩席在線；明最後在線 T0，華為 T0+26 秒；時鐘已達 T0+30 秒
- **輸入**：M 以原 Bearer 送 O18/G/1/2
- **觀測通道**：HTTP 回應；獨立資料連線的首次唯讀 `savedGame(roomId)` 和 獨立資料連線的首次唯讀 `members(roomId)`；取證前無後續 sync
- **預期輸出**：403 RECONNECT_EXPIRED；保存 result=timeout，勝方 H；遭拒的離房不釋位
- **必須不變**：原棋局與棋步，未釋位成員的最後在線值
- **預期 Red**：首讀結果為 in_progress，或 HTTP 未回應指定結果
- **需求依據**：FR-010、FR-016

#### BE-40 H 在華最後在線 +26 秒時嘗試落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止期限與落子競合時對原身分確認錯誤結果
- **前置條件**：Fixture 「期限棋局」；明最後在線 T0，華為 T0+26 秒；時鐘已達 T0+30 秒
- **輸入**：H 以原 Bearer 送 O18/G/2/2
- **觀測通道**：HTTP 回應；獨立資料連線的首次唯讀 `savedGame(roomId)` 和 獨立資料連線的首次唯讀 `members(roomId)`；取證前無後續 sync
- **預期輸出**：409 GAME_FINISHED；保存 result=timeout，勝方 H；遭拒的離房不釋位
- **必須不變**：原棋局與棋步，未釋位成員的最後在線值
- **預期 Red**：首讀結果為 in_progress，或 HTTP 未回應指定結果
- **需求依據**：FR-010、FR-016

#### BE-41 M 在華最後在線 +20 秒時嘗試落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止期限與落子競合時對原身分確認錯誤結果
- **前置條件**：Fixture 「紅先空盤」且先於 T0 以 sync 確認兩席在線；明最後在線 T0，華為 T0+20 秒；時鐘已達 T0+30 秒
- **輸入**：M 以原 Bearer 送 O18/G/1/2
- **觀測通道**：HTTP 回應；獨立資料連線的首次唯讀 `savedGame(roomId)` 和 獨立資料連線的首次唯讀 `members(roomId)`；取證前無後續 sync
- **預期輸出**：403 RECONNECT_EXPIRED；保存 result=in_progress，勝方 null；遭拒的離房不釋位
- **必須不變**：原棋局與棋步，未釋位成員的最後在線值
- **預期 Red**：首讀結果為 timeout，或 HTTP 未回應指定結果
- **需求依據**：FR-010、FR-016

#### BE-42 H 在華最後在線 +20 秒時嘗試落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止期限與落子競合時對原身分確認錯誤結果
- **前置條件**：Fixture 「期限棋局」；明最後在線 T0，華為 T0+20 秒；時鐘已達 T0+30 秒
- **輸入**：H 以原 Bearer 送 O18/G/2/2
- **觀測通道**：HTTP 回應；獨立資料連線的首次唯讀 `savedGame(roomId)` 和 獨立資料連線的首次唯讀 `members(roomId)`；取證前無後續 sync
- **預期輸出**：409 GAME_PAUSED；保存 result=in_progress，勝方 null；遭拒的離房不釋位
- **必須不變**：原棋局與棋步，未釋位成員的最後在線值
- **預期 Red**：首讀結果為 timeout，或 HTTP 未回應指定結果
- **需求依據**：FR-010、FR-016、FR-009

#### BE-43 M 在華最後在線 +0 秒時嘗試落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止期限與落子競合時對原身分確認錯誤結果
- **前置條件**：Fixture 「紅先空盤」且先於 T0 以 sync 確認兩席在線；明最後在線 T0，華為 T0+0 秒；時鐘已達 T0+30 秒
- **輸入**：M 以原 Bearer 送 O18/G/1/2
- **觀測通道**：HTTP 回應；獨立資料連線的首次唯讀 `savedGame(roomId)` 和 獨立資料連線的首次唯讀 `members(roomId)`；取證前無後續 sync
- **預期輸出**：403 RECONNECT_EXPIRED；保存 result=void，勝方 null；遭拒的離房不釋位
- **必須不變**：原棋局與棋步，未釋位成員的最後在線值
- **預期 Red**：首讀結果為 in_progress，或 HTTP 未回應指定結果
- **需求依據**：FR-010、FR-016

#### BE-44 M 在華最後在線 +26 秒時嘗試離房

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止期限與離房競合時對原身分確認錯誤結果
- **前置條件**：Fixture 「期限棋局」；明最後在線 T0，華為 T0+26 秒；時鐘已達 T0+30 秒
- **輸入**：M 以原 Bearer 送 `{operationId: O18}`
- **觀測通道**：HTTP 回應；獨立資料連線的首次唯讀 `savedGame(roomId)` 和 獨立資料連線的首次唯讀 `members(roomId)`；取證前無後續 sync
- **預期輸出**：403 RECONNECT_EXPIRED；保存 result=timeout，勝方 H；遭拒的離房不釋位
- **必須不變**：原棋局與棋步，未釋位成員的最後在線值
- **預期 Red**：首讀結果為 in_progress，或 HTTP 未回應指定結果
- **需求依據**：FR-010、FR-016

#### BE-45 H 在華最後在線 +26 秒時嘗試離房

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止期限與離房競合時對原身分確認錯誤結果
- **前置條件**：Fixture 「期限棋局」；明最後在線 T0，華為 T0+26 秒；時鐘已達 T0+30 秒
- **輸入**：H 以原 Bearer 送 `{operationId: O18}`
- **觀測通道**：HTTP 回應；獨立資料連線的首次唯讀 `savedGame(roomId)` 和 獨立資料連線的首次唯讀 `members(roomId)`；取證前無後續 sync
- **預期輸出**：200，離房成功；保存 result=timeout，勝方 H；遭拒的離房不釋位
- **必須不變**：原棋局與棋步，未釋位成員的最後在線值
- **預期 Red**：首讀結果為 in_progress，或 HTTP 未回應指定結果
- **需求依據**：FR-010、FR-016

#### BE-46 M 在華最後在線 +20 秒時嘗試離房

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止期限與離房競合時對原身分確認錯誤結果
- **前置條件**：Fixture 「期限棋局」；明最後在線 T0，華為 T0+20 秒；時鐘已達 T0+30 秒
- **輸入**：M 以原 Bearer 送 `{operationId: O18}`
- **觀測通道**：HTTP 回應；獨立資料連線的首次唯讀 `savedGame(roomId)` 和 獨立資料連線的首次唯讀 `members(roomId)`；取證前無後續 sync
- **預期輸出**：403 RECONNECT_EXPIRED；保存 result=in_progress，勝方 null；遭拒的離房不釋位
- **必須不變**：原棋局與棋步，未釋位成員的最後在線值
- **預期 Red**：首讀結果為 timeout，或 HTTP 未回應指定結果
- **需求依據**：FR-010、FR-016

#### BE-47 H 在華最後在線 +20 秒時嘗試離房

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止期限與離房競合時對原身分確認錯誤結果
- **前置條件**：Fixture 「期限棋局」；明最後在線 T0，華為 T0+20 秒；時鐘已達 T0+30 秒
- **輸入**：H 以原 Bearer 送 `{operationId: O18}`
- **觀測通道**：HTTP 回應；獨立資料連線的首次唯讀 `savedGame(roomId)` 和 獨立資料連線的首次唯讀 `members(roomId)`；取證前無後續 sync
- **預期輸出**：200，認輸離房；保存 result=resignation，勝方 M；遭拒的離房不釋位
- **必須不變**：原棋局與棋步，未釋位成員的最後在線值
- **預期 Red**：首讀結果為 in_progress，或 HTTP 未回應指定結果
- **需求依據**：FR-010、FR-016

#### BE-48 M 在華最後在線 +0 秒時嘗試離房

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止期限與離房競合時對原身分確認錯誤結果
- **前置條件**：Fixture 「期限棋局」；明最後在線 T0，華為 T0+0 秒；時鐘已達 T0+30 秒
- **輸入**：M 以原 Bearer 送 `{operationId: O18}`
- **觀測通道**：HTTP 回應；獨立資料連線的首次唯讀 `savedGame(roomId)` 和 獨立資料連線的首次唯讀 `members(roomId)`；取證前無後續 sync
- **預期輸出**：403 RECONNECT_EXPIRED；保存 result=void，勝方 null；遭拒的離房不釋位
- **必須不變**：原棋局與棋步，未釋位成員的最後在線值
- **預期 Red**：首讀結果為 in_progress，或 HTTP 未回應指定結果
- **需求依據**：FR-010、FR-016

#### BE-49 逾期前的致勝欄不可搶先改寫逾時裁定

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止原本會連四的落子在期限生效後改寫裁定
- **前置條件**：Fixture「紅先空盤」；前六手欄 1、2、1、2、1、2 均在 T0 依序確認。M 最後在線 T0，H 在 T0+26 秒報到
- **輸入**：時鐘到 T0+30 秒時，當前玩家 M 以原憑證送 O17/G/7/1
- **觀測通道**：HTTP 回應與 獨立資料連線的首次唯讀 `savedGame(roomId)`、獨立資料連線的首次唯讀 `members(roomId)`；不送其他命令
- **預期輸出**：403 RECONNECT_EXPIRED，首讀為 timeout、勝方 H，且只保存 6 手
- **必須不變**：前六手、兩席皆未報到
- **預期 Red**：接受第 7 手，保存 connect_four、勝方 M
- **需求依據**：FR-005、FR-006、FR-010、FR-016

#### BE-50 服務重啟在期限內保留一手與原座

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止重啟把重連當成新的席位
- **前置條件**：Fixture「期限棋局」；明最後在線 T0、華 T0+26 秒
- **輸入**：保持同一資料庫關閉再開啟服務，將時鐘控制於 T0+29.999999 秒，明以原 Bearer sync，房外小美以 C 嘗試 join
- **觀測通道**：明的 sync、房外加入回應、獨立資料連線的首次唯讀 `savedGame(roomId)`
- **預期輸出**：明 200、原 R/M/G、原席、moveCount=1、第 1 欄紅棋、currentMemberId=H、turnNumber=2、result=in_progress、status=playing；小美遭拒且無房快照
- **必須不變**：R/M/H/G、原棋步及輪替
- **預期 Red**：明被視為房外或回空盤
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### FE-06 一手棋局分別驗證返回與逾期

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／棋盤、等待重連、原分頁續局
- **意圖**：防止實際頁面斷線後遺失原盤或顯示不當結果
- **前置條件**：Fixture「雙頁開局」；兩個獨立樣本，每局明先下第 1 欄，華頁確認後記最後在線基準；環境段「受控斷線」
- **輸入**：
  1. 兩局都隔離小明連線；讓小華在線並推至明滿 5 秒，交付小華的一次成功同步。
  2. 第一局將明恢復於 29 秒；使用原分頁重整並交付同步，未更換身分。
  3. 第二局讓明到 30 秒時仍無同步，讓華在最近 4 秒內同步並交付到期後的同步，再嘗試讓明以原分頁返回。
- **觀測通道**：兩頁棋盤、已確認手數、席位、回合、鎖盤及回報訊息
- **預期輸出**：
  1. 小華顯示「等待重連」、紅棋仍在第 1 欄底列且無法落子。
  2. 兩席與房碼一致，仍為已下 1 手；小華見「輪到你了」，小明見「等待對手落子」。
  3. 華看見對手重連逾時且自己勝利；棋盤鎖定，明逾期返回亦不能操作或改判。
- **必須不變**：兩局自第 1 手後都保留原本紅棋與 1 手
- **預期 Red**：返回顯示空盤或超時還允許落子
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-07 確認離房後對方畫面顯示認輸

- **類型**：TDD Slice
- **介面／seam**：F3／離開房間
- **意圖**：防止離房成功卻讓對手以為仍在對局
- **前置條件**：Fixture「雙頁開局」
- **輸入**：明按「離開房間」並確認「離開將判為認輸」；交付華的後續同步
- **觀測通道**：華頁終局及落子欄
- **預期輸出**：顯示「小華獲勝。小明已認輸」並停用各欄
- **必須不變**：原空盤與兩席原棋色
- **預期 Red**：華仍見「輪到你了」且欄可用
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

#### BE-51 合法聊天保留純文字且不改棋局

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止聊天寫入改動既有棋局
- **前置條件**：Fixture「期限棋局」；時鐘留 T0
- **輸入**：小明送 `{operationId: O61, messageText: "<b>將軍</b>"}`，小華送 `{operationId: O62, messageText: "換你"}`，華再 GET messages
- **觀測通道**：HTTP 收據、`GET /api/online/rooms/{roomId}/messages`、獨立資料連線的首次唯讀 `savedGame(roomId)`、獨立資料連線的首次唯讀 `members(roomId)`
- **預期輸出**：兩次成功，GET 恰好 [(1,M,小明,"<b>將軍</b>"), (2,H,小華,"換你")]，盤面一手與回合 H
- **必須不變**：原棋局、一手棋步、結果與兩席最後在線時間（`members(roomId)`）
- **預期 Red**：寄訊息後 game 落子增加，或讀回字串不是原字串
- **需求依據**：FR-012、FR-014、US3-1、US3-3

#### BE-52 重送訊息回原收據

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止重送產生重複訊息
- **前置條件**：Fixture「兩則訊息」
- **輸入**：小明以原憑證重送 O61/"<b>將軍</b>"，再以 O61/"不同文字" 送出
- **觀測通道**：兩份回應及 `GET /api/online/rooms/{roomId}/messages`
- **預期輸出**：相同操作 200 且收據相同；不同輸入 409 OPERATION_CONFLICT
- **必須不變**：GET messages 原兩則、內容與順序
- **預期 Red**：出現第 3 則訊息
- **需求依據**：FR-016

#### BE-53 不同玩家同時送訊取得唯一序號

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止同房併發聊天生出相同序號
- **前置條件**：Fixture「兩則訊息」
- **輸入**：同時送小明 O63/"你好" 與小華 O64/"收到"，均在途且不重送
- **觀測通道**：回應收據及 `GET /api/online/rooms/{roomId}/messages`
- **預期輸出**：兩份收據序號集合恰好 3、4，GET 順序 1、2、3、4 且依收據配同一發訊者、內容
- **必須不變**：原兩則與其順序
- **預期 Red**：兩個成功收據均為 3
- **需求依據**：FR-012、FR-016

#### BE-54 拒絕房外訪客讀取

- **類型**：TDD Slice
- **介面／seam**：B4、B3／`GET /api/online/rooms/{roomId}/messages`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止房外憑證讀到已存在訊息
- **前置條件**：Fixture「兩則訊息」
- **輸入**：小美以自己的 Bearer 在同一 R 分別呼叫 GET messages 和 POST sync
- **觀測通道**：小美的 HTTP 回應與明的唯讀 GET
- **預期輸出**：皆 403 ROOM_FORBIDDEN；兩個回應都沒有 room、messages 或已存在文字
- **必須不變**：明讀回訊息原順序及內容
- **預期 Red**：小美回應含「換你」
- **需求依據**：FR-013、SC-005、US3-2

#### BE-55 拒絕房外訪客寫入

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外憑證在同房新增訊息
- **前置條件**：Fixture「兩則訊息」
- **輸入**：小美送 `{operationId: O63, messageText: "房外"}`
- **觀測通道**：小美回應與明的唯讀 GET
- **預期輸出**：403 ROOM_FORBIDDEN，無訊息收據
- **必須不變**：明讀回原兩則與順序
- **預期 Red**：明讀到第 3 則「房外」
- **需求依據**：FR-013、FR-016、US3-2

#### BE-56 空白訊息不新增

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止把純空白保存成聊天記錄
- **前置條件**：Fixture「兩則訊息」
- **輸入**：小明送 O63 及恰好兩個普通空格
- **觀測通道**：HTTP 回應及 `GET /api/online/rooms/{roomId}/messages`
- **預期輸出**：400 MESSAGE_BLANK
- **必須不變**：原兩則及順序
- **預期 Red**：GET 出現空白第 3 則
- **需求依據**：FR-013、US3-2

#### BE-57 聊天長度按 Unicode 碼位判定

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止字數界線誤按 UTF-16 長度計算
- **前置條件**：Fixture「兩則訊息」；每種長度以獨立樣本執行
- **輸入**：小明送 O63；內容為 U+1F600 分別連續 99、100、101 次
- **觀測通道**：HTTP 回應及 `GET /api/online/rooms/{roomId}/messages`
- **預期輸出**：99 與 100 均 200、GET 恰好新增序號 3 且原字串；101 為 400 MESSAGE_TOO_LONG、零筆新增
- **必須不變**：各樣本原 1、2 兩則順序及內容
- **預期 Red**：100 個補充平面碼位被拒絕
- **需求依據**：FR-013、US3-2

#### BE-58 讀取、發訊都不替暫離席報到

- **類型**：TDD Slice
- **介面／seam**：B4、D3／`GET /api/online/rooms/{roomId}/messages`、`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止聊天操作延長重連期限
- **前置條件**：Fixture「兩則訊息」；明最後在線 T0，華 T0+4 秒確認，時鐘 T0+5 秒
- **輸入**：明以原 Bearer GET messages、讀 members；再發 O63/"我還在"，立即再次讀 members；GET 回讀新文字
- **觀測通道**：公開訊息回應及兩次 獨立資料連線的首次唯讀 `members(roomId)`、獨立資料連線的首次唯讀 `savedGame(roomId)`
- **預期輸出**：兩個聊天操作成功，新增文字可讀；M 最後在線仍為 T0，H 為 T0+4 秒
- **必須不變**：原回合、一手棋步及進行中結果
- **預期 Red**：任一次首讀 M 最後在線改為 T0+5 秒
- **需求依據**：FR-010、FR-012

#### BE-59 M 發訊時明到期、華最後在線 +26 秒

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止發訊把期限裁定或發訊權限處理錯誤
- **前置條件**：Fixture「兩則訊息」；明最後在線 T0，華 T0+26 秒；推進至 T0+30 秒後首個目標命令為這次發訊
- **輸入**：M 用原 Bearer 送 O63/"到期測試"
- **觀測通道**：HTTP 回應；先獨立唯讀 `savedGame(roomId)` 和 `members(roomId)`，再由未到期席以 `GET /api/online/rooms/{roomId}/messages` 讀訊息，全程無後續 sync
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 result=timeout、勝方 H。拒絕回應無訊息收據，原清單維持。
- **必須不變**：M/H 最後在線值與原盤、原兩則的相對順序
- **預期 Red**：保存結果為 in_progress，或逾期席取得成功收據
- **需求依據**：FR-010、FR-012、FR-016

#### BE-60 H 發訊時明到期、華最後在線 +26 秒

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止發訊把期限裁定或發訊權限處理錯誤
- **前置條件**：Fixture「兩則訊息」；明最後在線 T0，華 T0+26 秒；推進至 T0+30 秒後首個目標命令為這次發訊
- **輸入**：H 用原 Bearer 送 O63/"到期測試"
- **觀測通道**：HTTP 回應；先獨立唯讀 `savedGame(roomId)` 和 `members(roomId)`，再由未到期席以 `GET /api/online/rooms/{roomId}/messages` 讀訊息，全程無後續 sync
- **預期輸出**：200，增加一則；首讀 result=timeout、勝方 H。成功收據序號 3，文字「到期測試」，清單新增該訊息。
- **必須不變**：M/H 最後在線值與原盤、原兩則的相對順序
- **預期 Red**：保存結果為 in_progress，或逾期席取得成功收據
- **需求依據**：FR-010、FR-012、FR-016

#### BE-61 M 發訊時明到期、華最後在線 +20 秒

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止發訊把期限裁定或發訊權限處理錯誤
- **前置條件**：Fixture「兩則訊息」；明最後在線 T0，華 T0+20 秒；推進至 T0+30 秒後首個目標命令為這次發訊
- **輸入**：M 用原 Bearer 送 O63/"到期測試"
- **觀測通道**：HTTP 回應；先獨立唯讀 `savedGame(roomId)` 和 `members(roomId)`，再由未到期席以 `GET /api/online/rooms/{roomId}/messages` 讀訊息，全程無後續 sync
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 result=in_progress、勝方 null。拒絕回應無訊息收據，原清單維持。
- **必須不變**：M/H 最後在線值與原盤、原兩則的相對順序
- **預期 Red**：保存結果為 timeout，或逾期席取得成功收據
- **需求依據**：FR-010、FR-012、FR-016

#### BE-62 H 發訊時明到期、華最後在線 +20 秒

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止發訊把期限裁定或發訊權限處理錯誤
- **前置條件**：Fixture「兩則訊息」；明最後在線 T0，華 T0+20 秒；推進至 T0+30 秒後首個目標命令為這次發訊
- **輸入**：H 用原 Bearer 送 O63/"到期測試"
- **觀測通道**：HTTP 回應；先獨立唯讀 `savedGame(roomId)` 和 `members(roomId)`，再由未到期席以 `GET /api/online/rooms/{roomId}/messages` 讀訊息，全程無後續 sync
- **預期輸出**：200，增加一則；首讀 result=in_progress、勝方 null。成功收據序號 3，文字「到期測試」，清單新增該訊息。
- **必須不變**：M/H 最後在線值與原盤、原兩則的相對順序
- **預期 Red**：保存結果為 timeout，或逾期席取得成功收據
- **需求依據**：FR-010、FR-012、FR-016

#### BE-63 M 發訊時明到期、華最後在線 +0 秒

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止發訊把期限裁定或發訊權限處理錯誤
- **前置條件**：Fixture「兩則訊息」；明最後在線 T0，華 T0+0 秒；推進至 T0+30 秒後首個目標命令為這次發訊
- **輸入**：M 用原 Bearer 送 O63/"到期測試"
- **觀測通道**：HTTP 回應；先獨立唯讀 `savedGame(roomId)` 和 `members(roomId)`；雙逾期僅核對拒絕及無收據，全程無後續 sync
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 result=void、勝方 null。拒絕回應無訊息收據；首讀不可確認訊息清單。
- **必須不變**：M/H 最後在線值與原盤、原兩則的相對順序
- **預期 Red**：保存結果為 in_progress，或逾期席取得成功收據
- **需求依據**：FR-010、FR-012、FR-016

#### BE-64 H 發訊時明到期、華最後在線 +0 秒

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止發訊把期限裁定或發訊權限處理錯誤
- **前置條件**：Fixture「兩則訊息」；明最後在線 T0，華 T0+0 秒；推進至 T0+30 秒後首個目標命令為這次發訊
- **輸入**：H 用原 Bearer 送 O63/"到期測試"
- **觀測通道**：HTTP 回應；先獨立唯讀 `savedGame(roomId)` 和 `members(roomId)`；雙逾期僅核對拒絕及無收據，全程無後續 sync
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 result=void、勝方 null。拒絕回應無訊息收據；首讀不可確認訊息清單。
- **必須不變**：M/H 最後在線值與原盤、原兩則的相對順序
- **預期 Red**：保存結果為 in_progress，或逾期席取得成功收據
- **需求依據**：FR-010、FR-012、FR-016

#### BE-65 訊息在服務重啟後維持原序

- **類型**：TDD Slice
- **介面／seam**：B4、D4、B3／`GET /api/online/rooms/{roomId}/messages`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止重啟使原房訊息遺失或重排
- **前置條件**：Fixture「兩則訊息」；兩席最後在線 T0
- **輸入**：停服務再重啟同一資料庫，時鐘 T0+1 秒；原身分小明先 GET messages，再 sync；原身分小華 GET messages
- **觀測通道**：兩個 GET 與小明的同步回應
- **預期輸出**：兩位 GET 與 sync.messages 均恰好同樣兩則且同序；同步原 R/M/G、手數 1、回合 H
- **必須不變**：訊息序號、文字、發訊者、座位及原盤
- **預期 Red**：重新啟動後訊息清單為空
- **需求依據**：FR-011、FR-015、SC-004、US3-1

#### FE-08 兩玩家與房外訪客驗證訊息及重整

- **類型**：Acceptance Journey
- **介面／seam**：F2、F4／聊天、原頁重整、房外限制
- **意圖**：防止聊天在重整後變序或暴露給房外
- **前置條件**：Fixture「雙頁開局」；明先落欄 1；第三個獨立訪客頁小美
- **輸入**：
  1. 明送「<b>將軍</b>」，華看到後送「換你」。
  2. 明在原分頁重整，交付恢復同步。
  3. 小美使用房碼進入流程並嘗試讀取該房；沒有任一玩家的原憑證。
- **觀測通道**：兩頁訊息文字、發訊者、DOM 中的文字呈現及盤面與回合；小美頁面及房外回應
- **預期輸出**：
  1. 雙方依序看到小明的「<b>將軍</b>」、小華的「換你」；第一則可讀到角括號且無由標記建立的 b 元素。
  2. 明恢復原席；兩頁仍以同序呈現同一發訊者與兩則文字。
  3. 小美看見 0 則這間房的聊天文字且未取得座位。
- **必須不變**：原棋子第 1 欄底列、1 手、回合小華在送訊與重整後保持
- **預期 Red**：重整後訊息變成「換你」在前，或小美看得到第 1 則
- **需求依據**：FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-2、US3-3

#### FE-09 空白及過長訊息提示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入
- **意圖**：防止使用者無法知道訊息遭拒的原因
- **前置條件**：Fixture「雙頁開局」；華先送「換你」
- **輸入**：明在獨立樣本填兩個普通空格與 101 個「好」，各按聊天送出控制
- **觀測通道**：明頁聊天輸入區與雙方訊息清單
- **預期輸出**：分別顯示「請輸入訊息」及「訊息最多 100 字」，草稿原樣保留
- **必須不變**：清單仍只有小華的「換你」
- **預期 Red**：超長輸入後沒有提示且草稿消失
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機前景雙頁已確認落子至對手畫面與新回合不超過 2 秒 | Acceptance Journey 中逐手斷言 | FE-01 | 需求指定單次可判定上限。合約沒有百分位門檻。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 建房與加入 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 席位上限與拒絕 | US1 | BE-03、BE-04、BE-10、FE-03 |
| FR-003 準備及單一開局 | US1 | BE-05、BE-06、FE-01 |
| FR-004 同步、輪次及防舊畫面 | US1 | BE-11、BE-27、FE-01、FE-02 |
| FR-005 落子規則與拒絕 | US1、US2 | BE-11、BE-12、BE-13、BE-14、BE-15、BE-16、BE-17、BE-18、BE-25、DB-12、DB-13、DB-14、DB-15、DB-16、BE-29、BE-49 |
| FR-006 勝負與和局 | US1、US2 | BE-19、BE-20、BE-21、BE-22、BE-23、BE-24、FE-01、BE-33、BE-49 |
| FR-007 等候離開與閉房 | US1 | BE-09、BE-10、FE-03 |
| FR-008 對局中認輸 | US2 | DB-20、BE-31、BE-32、FE-07 |
| FR-009 暫離及暫停 | US2 | BE-29、BE-30、BE-42、FE-06 |
| FR-010 期限、返回與裁定 | US1、US2、US3 | BE-27、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、DB-21、BE-28、BE-30、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、BE-46、BE-47、BE-48、BE-49、BE-50、FE-06、BE-58、BE-59、BE-60、BE-61、BE-62、BE-63、BE-64 |
| FR-011 原身分重整與重啟 | US2、US3 | BE-28、BE-50、FE-06、BE-65 |
| FR-012 聊天室順序與棋局隔離 | US3 | BE-51、BE-53、BE-58、BE-59、BE-60、BE-61、BE-62、BE-63、BE-64、FE-08 |
| FR-013 聊天室權限與內容界線 | US3 | BE-54、BE-55、BE-56、BE-57、FE-08、FE-09 |
| FR-014 純文字 | US3 | BE-51、FE-08 |
| FR-015 保存與恢復 | US1、US2、US3 | DB-01、DB-02、DB-03、BE-11、BE-27、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、BE-31、BE-34、BE-35、BE-36、BE-37、BE-38、BE-50、FE-06、BE-65、FE-08 |
| FR-016 授權、重送及競合 | US1、US2、US3 | BE-03、BE-06、BE-07、BE-08、BE-10、BE-17、BE-18、BE-25、BE-26、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、DB-21、BE-31、BE-33、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、BE-46、BE-47、BE-48、BE-49、BE-52、BE-53、BE-55、BE-59、BE-60、BE-61、BE-62、BE-63、BE-64 |
| FR-017 既有模式 | US1 | FE-04 |
| FR-018 指定外觀 | US1 | FE-05 |
| NFR-001 本機雙頁 2 秒內同步 | US1 | FE-01 |
| SC-001 七手直連四 | US1 | FE-01 |
| SC-002 2 秒呈現對手落子 | US1 | FE-01 |
| SC-003 同手同時送兩次只增一手 | US1 | BE-17 |
| SC-004 原身分回到已確認狀態 | US3 | BE-65、FE-08 |
| SC-005 房內可見與房外隔離 | US3 | BE-54、FE-08 |

- 僅後端或資料保護的細節包括 SC-003、FR-016 的請求競爭、FR-005 的錯誤手數及越界輸入。有權取證的公開 HTTP 與持久化查詢可以直接辨識實際寫入，UI 不保證可觸發非法操作或控制兩請求重疊。
- FR-017、FR-018、NFR-001、SC-002 只由瀏覽器驗證。後端沒有模式畫面、棋色字體、頁面呈現或使用者的計時觀測。SC-001 由瀏覽器驗七手旅程，後端另驗連四與棋步。
- 跨故事 FR-015 以部位分工。US2 讀回原席、棋步、回合與結果，US3 以重啟和原頁恢復驗訊息順序與席位、盤面。

## 風險與未涵蓋

- **HTTP 期限裁定的歸因**。BE-34 等 HTTP 案保留實際授權、錯誤碼、回應及提交後首讀。reference 的 online profile 啟用定時排程，測試環境無已查證的關閉、屏障或寫入者事件。即使只前進 Clock，排程也可能在命令前完成相同裁定。先讀 savedGame/members 可確認保存值，仍無法在請求與排程重疊時證明 HTTP 命令自身寫入。不能以固定等待、反覆請求或後續 sync 當證據。
- **隔離後的證據範圍**。同步 DB-08、落子 DB-12、離房 DB-17 及各自的在線／暫離／雙到期變體，都使用停掉 HTTP context 後的同房資料與相同成員憑證雜湊直接操作 Store，再用新連線首讀。這排除了排程、瀏覽器與其他請求，並可抓到漏存、錯序、先拒絕未提交及偷偷續期。Store 的完整交易、授權、對時能力尚待實作時驗證。HTTP 案另外驗接線與原憑證，但不從兩層結果推論所有 HTTP 分支都曾獨立寫入。
- **發訊的期限歸因與等待狀態**。BE-59 等案例驗拒絕、訊息副作用及已保存裁定。Service/Store 公開宣告沒有同等發訊命令；GET messages 只讀訊息，savedGame/members 只讀保存棋局及最後在線時間，均無已證實的公開唯讀房間 status 檢視。仍待可隔離排程的命令入口或順序／寫入者證據。首次同步可以驗 paused 回傳；不能由後續同步證明較早拒絕的命令已保存 paused。雙方未終局時暫停快照的 currentMemberId/turnNumber 允許保留，鎖盤以 status 與畫面判定。
- **定時接線及失敗回滾**。DB-04 等 Store 案證明單獨評估的已提交終局與不續期。排程宣告只有 fixedDelay，無可控執行或完成通知。尚不能用未經驗證的排程等待證明線上接線或單獨落庫。缺公開故障注入與查回收據交易失敗證據，無法獨立驗證提交前半段失敗、定時回滾，以及碰撞修復期間交易先後。
- **再讀與交易競合**。同次重送由 BE-17 比對原收據與保存的一手，不能只看兩個成功回應；補位由 BE-09 先讀準備，再送加入；舊畫面由 FE-02 確認新盤呈現後才交舊回應。沒有公開交易屏障能保證鎖競合順序，併發案驗允許的結果集合。不同房的晚到畫面、跨房收據鍵競合及失敗操作的完整重放矩陣未另排案例。跨相異操作的終局交錯可驗已確定後不可覆寫，不能據此聲稱已涵蓋所有在途交錯。
- **可執行性與前端環境**。這是新系統規劃。研究摘錄僅顯示測試可啟動同容器的新 HTTP context、注入 Clock 與固定首手；注入是否確實接上生產路徑、黃先設定、動態前端時序及回應延後能力待可執行應用確認。既有人機策略細節不在輸入中，只驗模式入口及可繼續落子。NFR 只主張指定的本機前景雙頁條件，正式網路與隨機分布無門檻。
