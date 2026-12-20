# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`spec.md`、`plan.md`、`techstack.md`、`research.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`。公開能力參照專案內 `reference/connect-four` 的宣告、唯讀摘錄與測試環境。
- **不納入**：
  - 規格列出的對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管和歷史對局清單，皆在此版本的開發範疇外。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建房、準備、落子和確認棋局提供後兩故事前提 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 以已確認一手的棋局驗證返回、主動離開與裁定 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 共用房間及棋局，並用原位恢復驗證訊息順序與期限交互作用 |

- 案例以依賴排序，本次順序恰與規格優先序一致。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `ui/plan.md` §3 O1/O5、§4–5 | US1 | 畫面 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `ui/plan.md` §2、§3 O2、§4–5 | US1、US2 | 畫面 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `ui/plan.md` §3 O3、§4–5 | US1、US2、US3 | 畫面 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `ui/plan.md` §3 O4、§4–5 | US3 | 畫面 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `contracts/openapi.yaml` createRoom、joinRoom、markReady | US1、US2 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `contracts/openapi.yaml` playMove、GameSnapshot | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `contracts/openapi.yaml` syncRoom、leaveRoom、RoomSnapshot | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `contracts/openapi.yaml` sendMessage、listMessages | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d2_game | US1、US2、US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d3_presence | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d4_messages | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL 8.4，公開 Store 交易與 HTTP 整合 | `mvn -f connect-four/backend/pom.xml verify` |
| 畫面 | F1、F2、F3、F4 | Playwright Chromium，獨立雙頁接實際前後端 | `npm --prefix connect-four/frontend run test:e2e` |

命令取自 `research.md` §4。D4 經 B4 寫入及唯讀取得，並以同一資料庫重啟驗保存。公開宣告尚無可直接取代 B4 的訊息存取入口。 前端狀態晚到採畫面組的受控公開回應，無需假定已存在可供 Node 測試的匯出函式。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1 | 憑證與房碼准入、並發席位、重送及只開一局 | 使用者是否看到房況 |
| `POST /api/online/rooms/{roomId}/moves` | B2 | HTTP 真實角色、合法手、拒絕、棋步收據與終局 | 排程同時可寫時的逾時歸因；畫面是否倒退 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3 | HTTP 授權、續期、原席恢復、認輸、房碼與到期裁定 | 只讀證據；sync 自身會評估與寫入 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | 聊天授權、寫入、收據、唯讀順序及重啟恢復 | 無等價獨立發送入口時，不能排除定時程序先寫裁定 |
| `OnlineRoomStore.createRoom`、`addMember`、`members` | D1、D3 | 保存席位、準備與最後在線值；members 顯示仍具有效席而非全歷史席位 | Bearer 轉換、HTTP 狀態、已釋席的歷史在線值 |
| `OnlineRoomStore.createGame`、`addMove`、`moves`、`savedGame` | D2 | 保存有序棋步、先手、結果及勝方，首次觀測不會補做裁定 | 純寫入輔助入口沒有合法行棋與授權語意；唯讀值未公開暫停狀態 |
| `OnlineRoomStore.play`、`leave`、`sync`、`assessRooms` | D2、D3 | 單一 Store 的交易、原憑證摘要、時間界線及持久化效果 | Bearer 驗證、HTTP 接線、排程是否已啟動及畫面 |
| 模式選單、建房加入、等候與準備 | F1 | 訪客流程、房況回饋與既有模式入口 | 資料庫競爭或實際亂數分布 |
| 對局棋盤、欄操作與公開回應交付 | F2 | 回合、盤面與終局可操作性、舊狀態、畫面同步時間 | 背景服務究竟由誰完成裁定 |
| 主動離開及原頁斷線、重整路徑 | F3 | 等待、指定的結果和原位恢復 | 對局結果保存的單一寫入者 |
| 房內發送和接收文字與原頁重整 | F4 | 暱稱、順序、字面文字與錯誤提示 | 儲存層交易中斷的回滾 |

### 可能改寫結果的公開入口

- **共通控制與取證**。依 `research.md` §3–4 與 Store 摘錄，`members`、`moves`、`savedGame` 由獨立連線 SELECT，可在命令返回後、不經續期或補寫取證。聊天室 `GET` 依 OpenAPI listMessages 唯讀，僅觀察訊息。HTTP sync、Service.sync、Store.sync 與 F3 輪詢可更新期限及補做裁定，排程呼叫 assessRooms 也可裁定。各案例先獨立取證，再允許可改寫的操作。真 HTTP 案例保留驗證實際 Bearer、JSON、傳輸結果和公開裁定。
- **落子與續局（DB-05、BE-27～BE-29、BE-31、BE-32、BE-34、FE-07）**。F2 的合法欄操作可落子，但暫停後 UI 鎖盤，且 F2/F3 頁面輪詢可代先裁定。用輪到小華、正確手數和欄驗同一業務操作，對照小華為有效在線者、本人逾期、對方離線但可返回、雙方到期，以及本人仍有期限但離線。B2 HTTP 和 Service.play 有角色與授權，但 online context 的排程控制未證；Service 宣告無獨立無排程啟動。Store.play 傳入相同原身分摘要、合法輸入、固定時點，在獨立連線邊界驗提交及拒絕副作用。OnlineRoom.play 只改領域棋局，evaluate/checkIn 沒落子，也無提交；Store.addMove 跳過合法性與裁定。這些入口不抵用 DB-05。sync、leave、messages 或 assessRooms 能補寫結果，皆在首讀前排除。
- **離開（BE-24、BE-25、BE-30、BE-33、DB-06、FE-08）**。等候房先唯讀查席位與準備，再用原房碼驗補位，避免新加入先清準備而遮蔽錯誤。對局中 F3、HTTP leave、Service.leave 與 Store.leave 都可執行原席離開。Store.leave 可把對局認輸和已生效的逾時放在同一次可歸因的獨立呼叫，涵蓋有效在線離開、到期者離開、雙到期和仍等另一席的分支。OnlineRoom.resign 不處理會籍和交易，finish 可給定結果但無原席離開語意。下一次 sync、合法 moves、messages 與 assessRooms 可能補寫裁定；對手另一次 leave 可能改寫當前結果，皆限制在首讀之後。
- **暫停、到期、返回（DB-03、DB-04、DB-07、BE-26～BE-29、BE-31、FE-07）**。F3 重整、B3 sync、Service.sync、Store.sync 和 OnlineRoom.checkIn 都有返回語意，前者帶實際分頁權限，後者僅處理領域狀態且沒有交易。Store.sync 保留原席資格及時間，具獨立 Store 控制；未到期續期和到期拒絕續期分案。Store.assessRooms 與排程同屬定時評估，沒有返回身分，DB-04 直接驗保存結果，不能代替 BE-31 的同步。評估純領域狀態的 OnlineRoom.evaluate 不證明交易。原頁和對手頁皆限制額外同步；同一固定時點的其他操作與排程可能先改結果，HTTP 的來源限制見風險。
- **發送及讀取（BE-35～BE-46、FE-09～FE-11）**。確定 F4 與 B4 POST messages 能以原角色發送，其他公開 Service、Store 與領域宣告未提供等價發送。GET messages 只取證，sync 可能補裁定及續期，排程、moves、leave 可補裁定，另一發送可寫入序號；首讀前隔離其它客戶端並用 GET 和 Store 讀值。對有效在線者、到期者、對方在線、對方仍離線及雙到期各核對保存。BE-45 保留實際 HTTP 效果，裁定歸因須另有排程隔離證據。
- **准入、準備、同手與狀態回應（BE-01～BE-25、FE-01～FE-03）**。F1/F2、B1/B2、Service 與 Store 的對應原命令可產生同一業務效果。Store.createRoom、addMember、createGame、addMove 只供前提及存讀試驗，無同一操作收據與合法資格。以 HTTP 的真實授權和獨立 Store 讀值檢查兩席、收據、棋步與結果，不以輪詢後的畫面取代並發斷言。唯讀首讀前排除另一操作，僅在被測並發組提交競爭者。晚到快照用 FE-02 控制交付順序，第一次畫面斷言後才釋放下一個同步，以免修復錯誤遮蔽失敗。

## 測試資料與環境

### 環境

- **資料庫**。使用 `research.md` §3–4 的 Testcontainers MySQL 8.4、`connect_four_test` 與正式 Flyway 遷移。每次案例的每組資料用新資料庫或清空所有線上房間、席位、在線、棋局、棋步、訊息和收據，並清空瀏覽器情境。重啟案例保留該組資料庫。Store 單獨測試用 `OnlineRoomStore(Connections)` 連同一個測試容器，完成遷移後不啟動 HTTP context 或排程，並用不同連線取證。
- **時間**。T0 是 2026-12-13T00:00:00Z。Store 命令使用指定 Clock 或傳入 T0 等絕對時點。HTTP 時鐘使用 `research.md` §3–4 所述的注入入口，跨重啟沿用同一時鐘。+n 表示 T0+n 秒，指定 4.999、5、5.001、29.999、30 觀測門檻。在跳到臨界時點前先以 Store.members 確認兩席最後在線值及固定欄序；到期後的首讀在當次請求返回後立即用唯讀入口。無固定休眠或反覆重試。
- **先手**。主路徑固定小明（紅）先手，小華（黃）後手。BE-10 另驗證選定小華先手。固定先手只驗決策接線與兩個可能輸出。
- **HTTP 時序**。使用隔離服務、各座位自己的 Bearer 與已知有效 roomId。鎖住其他頁面與請求，首讀前不送任何額外 sync。定時評估的實際隔離入口尚未確認，若能以測試啟動條件證明排程沒有介入，HTTP 首讀也能驗歸因；否則保留 HTTP 外部結果，把可隔離的落子、離開與返回交易歸因交由 DB-03～DB-07，發訊裁定的寫入來源列為未涵蓋。這不是額外人工確認閘門。
- **雙頁**。測試服務依研究使用 8194、5194，Chromium 獨立情境，兩頁前景且本機無額外延遲。FE-01 的時計以可觀測的成功落子確認為起點，當對手畫面呈現同手棋與新回合即停止，兩事件用同一單調計時來源。FE-02 僅透過公開回應交付及畫面取證。
- **雙頁時序**。FE-07 用注入業務時間並隔離指定分頁的連線。在跳到指定業務時點前依已完成同步的回應與最後在線唯讀結果確認前提。若要只驗第一次恢復，先攔住其他頁的輪詢，讓既定的同步成功後才繼續。以相同注入時間驗收 5 秒暫停與 30 秒到期。真 HTTP 內的定時程序可共同完成裁定，雙頁旅程驗可見結果。
- **識別值**。每頁有獨立預先產生的高熵 Bearer；「新操作」為測試端為每個命令提供的不同合法 UUID，重送沿用首次 UUID 與內容。HTTP 的 roomId、code、memberId、gameId 都取首次建立、加入或開局的回應。Store 測試由測試端以不同 UUID 明確提供建房、建局資料，原身分摘要及原操作請求摘要使用該宣告要求的對應值。並發資料於各自新房開始；以完成或有效首讀事件建立先後次序。
- **欄序**。從左至右 1–7，序列第 n 項以當前玩家、原 gameId、turnNumber=n、新操作識別提交。最後一手前需確認已接受之前全部棋步。在同一固定時刻準備及提交一般規則案例，避免因時間遺失行棋資格。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 小明等候房 | 小明一席、K7M4PX | 按 DB-01 的公開 createRoom 及識別值建立。 | US1 DB-01 之後 |
| 小明等候房 | 小明獨自等候 | 小明 POST rooms，暱稱小明，取回房碼和識別。 | US1 BE-01 之後 |
| 兩席等候房 | 小明、小華皆未準備 | 小明等候房，小華 POST join，傳實際房碼、暱稱小華、新操作。 | US1 BE-03 之後 |
| 小明已準備 | 小明準備、小華未準備 | 兩席等候房，小明 POST ready、新操作。 | US1 BE-09 之後 |
| 空棋局 | 先手小明、空盤 | 小明已準備，小華 POST ready、新操作，取得本局 gameId。 | US1 BE-10 之後 |
| 一手棋局 | 小明第 1 欄底列，輪小華第 2 手 | 空棋局，小明 POST moves，turnNumber=1、columnNumber=1、新操作、本局 gameId。 | US1 BE-11 之後 |
| 七手直連四 | 小明勝且已終局 | 空棋局，依欄序 1,2,1,2,1,2,1。 | US1 BE-20 之後 |
| 已關等候房 | 小明最後一席已離去，原房碼失效 | 小明等候房，小明 POST leave、新操作。 | US1 BE-25 之後 |
| 雙頁空盤 | 小明、小華各自前景頁，已準備 | 獨立頁在「線上雙人」建房加入，兩方按「準備」。 | US1 FE-01 之後 |
| 雙頁一手棋局 | 同房兩頁已確認紅棋第 1 欄底格 | 雙頁空盤，小明按第 1 欄。 | US1 FE-01 之後 |
| Store 一手棋局 | 小明與小華原席，最後在線 T0，1 手 | Store 小明等候房，按 DB-02 公開 addMember 與 createGame，addMove(gameId,1,1)。 | US1 DB-02 之後 |
| Store 分時在線 | 一手棋局，兩席最後在線為各案時點 | Store 一手棋局；於各案指定時點用指定席的 tokenHash 呼叫 Store.sync，另一席保持 T0；若兩席均 T0，略過續期。 | US2 DB-03 之後 |
| 分時在線的棋局 | HTTP 建立的一手棋局，最後在線為各案時點 | 一手棋局，T0 以兩席的摘要呼叫 Store.sync 立基準。到各案指定時刻再讓對應原席用 Store.sync 更新，另一席保持 T0。以 members 首讀確認。 | US2 DB-03 之後 |
| 房內已有訊息 | 原棋局一手，只有小明第 1 則「好」 | 一手棋局，小明在 T0 用新操作 POST messages，messageText 為「好」。 | US3 BE-35 之後 |

**欄序驗算**。連四組 `1,2,1,2,1,2,1` 是小明直向；`1,7,2,7,3,6,4` 是小明向右成橫連四；`1,2,2,3,7,3,3,4,7,4,6,4,4` 是小明由左往右上斜，將每欄換成 8 減欄號是往右下斜。下列和局序列 42 格皆滿且沒有連四，滿盤連四組前 41 手未終局，第 42 手由小華連四。滿欄對照為第 3 欄交替連投 6 手，無連四。

- 和局組 `1,1,5,7,4,1,4,7,3,6,7,5,4,5,6,2,2,7,5,5,7,7,1,2,2,2,2,6,1,3,1,6,5,4,6,4,6,3,3,4,3,3`
- 滿盤連四組 `3,6,7,5,1,2,7,6,7,4,1,6,3,2,2,7,7,2,5,1,3,4,7,1,5,2,5,5,6,6,1,2,6,4,5,3,4,4,3,4,3,1`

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

- 「等於」、「相同」、「不變」依列出的值逐項比對，盤面逐格、棋步按手數、訊息按序號。棋局只列部分欄時只比那些欄。ID 以明列來源比對。「恰好」比對成員與總數，單獨要求順序時逐項比較。
- 「包含」、「不含」依 JSON 的結構與欄值比對。畫面文字依所列字串比對。畫面「鎖盤」是全部欄按鈕均不可操作。「非空」是有值且非空字串。
- 「拒絕」觀察 HTTP 錯誤或 Store 可觀察的拒絕回傳／例外。若版本或狀態有多個可接受的錯誤，僅比對列出的業務結果或合約唯一代碼。保存結果就用固定時點的唯讀輸出比對，不推論未觀察的中間狀態。
- 「2 秒內」計算確認成功到對手呈現同一手及新回合的單調時間，採 ≤2.000 秒。

### US1 與朋友從建房玩到終局（開發順序 1）

- **Independent Test**：由 FE-01 驗證。

#### DB-01 建房後可用原房識別讀回席位

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.createRoom、members
- **意圖**：防止房間確認後讀不到原席位
- **前置條件**：環境段「資料庫」與「識別值」
- **輸入**：以測試指定 roomId、房碼 `K7M4PX`、小明的測試 memberId、暱稱 `小明`、小明憑證摘要與 T0 呼叫 createRoom。
- **觀測通道**：命令返回後由新連線呼叫 OnlineRoomStore.members(roomId)。
- **預期輸出**：成員恰好有小明，識別等於傳入的 memberId，ready 為 false。
- **必須不變**：無。輸入前沒有本案可讀的既有狀態。
- **預期 Red**：成員清單為空。
- **需求依據**：FR-015

#### DB-02 保存棋局及一列落點

- **類型**：TDD Slice
- **介面／seam**：D2／OnlineRoomStore.addMember、createGame、addMove、savedGame、moves
- **意圖**：防止已確認的棋步讀回時消失
- **前置條件**：Fixture「Store 小明等候房」。用 addMember 以小華的 memberId、`小華`、YELLOW、憑證摘要與 T0 加入，並用 createGame(roomId, 測試指定 gameId, 小明 memberId, T0) 開空局。
- **輸入**：呼叫 addMove(gameId, 1, 7)。
- **觀測通道**：寫入返回後由新連線讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.moves(gameId)。
- **預期輸出**：棋局識別等於傳入的 gameId，棋步恰好是 (1,7)。
- **必須不變**：先手識別等於 createGame 傳入的小明 ID。
- **預期 Red**：棋局可讀但棋步清單為空。
- **需求依據**：FR-015

#### BE-01 建房回傳可分享的房碼

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：防止建房沒有分配可辨識的席位
- **前置條件**：環境段「資料庫」與「識別值」
- **輸入**：小明以原憑證送 {operationId: 新操作, nickname: "小明"}。
- **觀測通道**：201 回應及 OnlineRoomStore.members(roomId)。
- **預期輸出**：201，`room.code` 非空，`room.status` 為 `waiting`，`room.youMemberId` 對應 `members` 中唯一一席小明，保存的成員識別相同。
- **必須不變**：無。輸入前沒有本案可讀的既有狀態。
- **預期 Red**：201 但 room.code 空白。
- **需求依據**：FR-001

#### BE-02 建房重送辨認原房

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：防止遺失回應後重送建立第二間房
- **前置條件**：Fixture「小明等候房」
- **輸入**：小明照原憑證與原操作重送 {operationId: 建房操作, nickname: "小明"}。
- **觀測通道**：兩次回應。
- **預期輸出**：201，原收據各欄相同。
- **必須不變**：`room.id`、`room.code`、`room.youMemberId` 等於原值。
- **預期 Red**：重送回傳另一個 room.id。
- **需求依據**：FR-016

#### BE-03 房碼加入同一房

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止加入回傳另一間房的席位
- **前置條件**：Fixture「小明等候房」
- **輸入**：小華以獨立憑證送 {operationId: 新操作, code: 小明建房回傳房碼, nickname: "小華"}。
- **觀測通道**：回應及 OnlineRoomStore.members(roomId)。
- **預期輸出**：201，`room.id` 和 `room.code` 等於小明建房值，小華為新增席，其成員識別、顏色與小明不同，保存的兩席與回應一致。
- **必須不變**：小明的 ID、暱稱與座位仍相同。
- **預期 Red**：回應顯示小華進入不同房間。
- **需求依據**：FR-001、US1-1

#### BE-04 同一席的加入重送回原收據

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止同一加入為同一憑證再分席
- **前置條件**：Fixture「兩席等候房」
- **輸入**：第一組小華送原 {operationId: 加入操作, code: 房碼, nickname: "小華"}。另一組從 Fixture「小明等候房」開始，小華以原分頁憑證及新 operationId，同時向此房送兩份相同加入，code 取此房建房的回應。
- **觀測通道**：兩份 201 回應與 OnlineRoomStore.members(roomId)。
- **預期輸出**：兩份回應的收據及小華的 memberId 相同。
- **必須不變**：已有兩席時，仍恰好小明與小華。
- **預期 Red**：第二次回 409 ALREADY_JOINED，或回傳另一個 memberId。
- **需求依據**：FR-016

#### BE-05 兩人競爭最後一席

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止兩個獨立加入都佔到同一空席
- **前置條件**：Fixture「小明等候房」
- **輸入**：小華、小美用各自憑證及不同 operationId 同時送各自的暱稱與同一房碼。
- **觀測通道**：兩份回應，同時請求完成後讀 OnlineRoomStore.members(roomId)。
- **預期輸出**：恰好一次 201、一次 409 `ROOM_FULL`，成員恰好是小明與 201 回應的加入者。
- **必須不變**：小明原席位相同。
- **預期 Red**：兩份回應都是 201。
- **需求依據**：FR-002、FR-016

#### BE-06 未知房碼拒絕加入

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止未知房碼被誤當成可入房
- **前置條件**：環境段「資料庫」與「識別值」
- **輸入**：小美送 {operationId: 新操作, code: "Z9Q0XY", nickname: "小美"}。
- **觀測通道**：回應。
- **預期輸出**：404 `ROOM_NOT_FOUND`。
- **必須不變**：無。輸入前沒有本案可讀的既有狀態。
- **預期 Red**：回 201 且帶房間。
- **需求依據**：FR-002

#### BE-07 操作識別不能換成其他輸入

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止不同的請求誤用原操作收據
- **前置條件**：Fixture「兩席等候房」
- **輸入**：小華以原加入的 operationId 與同房碼改送 nickname "小美"。
- **觀測通道**：回應及 OnlineRoomStore.members(roomId)。
- **預期輸出**：409 `OPERATION_CONFLICT`。
- **必須不變**：兩席、暱稱和準備狀態與原值相同。
- **預期 Red**：201 且重播原小華收據。
- **需求依據**：FR-016

#### BE-08 第三人不能替原席準備

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST /api/online/rooms/{roomId}/ready、OnlineRoomStore.members
- **意圖**：防止非會員替另一席準備
- **前置條件**：Fixture「兩席等候房」
- **輸入**：小美帶原房碼及自己的 Bearer，以目標 roomId 發 POST ready，body {operationId: 新操作}。
- **觀測通道**：回應及立即用獨立連線讀 OnlineRoomStore.members(roomId) 與 savedGame(roomId)。
- **預期輸出**：403 ROOM_FORBIDDEN，沒有新棋局。
- **必須不變**：小明與小華的身分與 ready=false 仍相同。
- **預期 Red**：拒絕後至少一席被設為 ready=true。
- **需求依據**：FR-016

#### BE-09 一席準備時仍等第二席

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止只有一人準備就開局
- **前置條件**：Fixture「兩席等候房」
- **輸入**：小明送 {operationId: 新操作}。
- **觀測通道**：回應。命令完成後立即讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)，期間沒有其他請求。
- **預期輸出**：200，小明 `ready=true`、小華 `ready=false`，`room.game=null`，保存查不到棋局。
- **必須不變**：兩席識別及座位不變。
- **預期 Red**：room.game 已有棋局。
- **需求依據**：FR-003

#### BE-10 雙準備只開一局空盤

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止開局重送建立另一局
- **前置條件**：Fixture「小明已準備」；並發組從 Fixture「兩席等候房」開始。
- **輸入**：小華送 {operationId: 新操作} 同一操作兩份，首讀後以另一個新操作識別再次準備。並發組同時送小明與小華各自的準備，分別指定兩種先手結果。
- **觀測通道**：回應。命令完成後立即讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)，期間沒有其他請求。
- **預期輸出**：兩席完成準備後，`room.status=playing`、`moveCount=0`、6×7 格皆空，`firstMemberId` 與 `currentMemberId` 等於該次指定先手。相同操作重送成功有同一收據。另一次準備後唯讀仍是原 gameId、先手與空盤。單房各成功開局回應與保存的 gameId 相同。
- **必須不變**：席位身分不變。
- **預期 Red**：重送的 gameId 與首次不同。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-11 落子落入最低空格

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止棋子浮在欄中
- **前置條件**：Fixture「空棋局」
- **輸入**：小明依次送 {operationId: 新操作, gameId: 本局, turnNumber: 1, columnNumber: 1}；另組從空棋局由小明投第 7 欄。
- **觀測通道**：回應。命令完成後立即讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)，期間沒有其他請求。
- **預期輸出**：200，盤面只有指定欄最底列的小明棋子，`lastMove.rowNumber=1`、`moveCount=1`，保存有對應的一手。
- **必須不變**：`game.id`、`firstMemberId` 不變。
- **預期 Red**：回應的 rowNumber 為 2。
- **需求依據**：FR-005

#### BE-12 落子只切換一次回合

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止合法手完成後仍輪到原玩家
- **前置條件**：Fixture「一手棋局」
- **輸入**：小華送 {operationId: 新操作, gameId: 本局, turnNumber: 2, columnNumber: 1}。
- **觀測通道**：回應。命令完成後立即讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)，期間沒有其他請求。
- **預期輸出**：200，底列上方第 2 列第 1 欄是小華，`moveCount=2`、`turnNumber=3`、`currentMemberId` 為小明。
- **必須不變**：第 1 手仍是小明在第 1 欄底列。
- **預期 Red**：`currentMemberId` 仍是小華。
- **需求依據**：FR-004、FR-005

#### BE-13 同一手同時重送只提交一次

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止同一手的重送多寫一顆棋
- **前置條件**：Fixture「空棋局」
- **輸入**：小明同時送兩份 {operationId: 同一新操作, gameId: 本局, turnNumber: 1, columnNumber: 1}。另組讓首次成功回應遺失，等提交完成後同內容重送。
- **觀測通道**：回應。命令完成後立即讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)，期間沒有其他請求。
- **預期輸出**：兩份 200 原收據相同，保存恰好一手 (1,1)，最後快照 `moveCount=1`、`turnNumber=2`、`currentMemberId` 為小華。
- **必須不變**：棋局識別及先手不變。
- **預期 Red**：已存兩顆棋，或兩份成功回應的收據不同。
- **需求依據**：FR-016、SC-003

#### BE-14 不同操作識別也不能多提交同一手

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止同一回合的兩個新操作都提交
- **前置條件**：Fixture「空棋局」
- **輸入**：小明同時用不同 operationId 送第 1 手，欄值各為 1、7。
- **觀測通道**：回應。命令完成後立即讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)，期間沒有其他請求。
- **預期輸出**：恰好一份 200、另一份拒絕。保存恰好有成功收據所列的那一手，次手仍為 2。
- **必須不變**：棋局識別及先手不變。
- **預期 Red**：兩份都是 200 或盤面新增兩手。
- **需求依據**：FR-005、FR-016

#### BE-15 後手不能搶第一手

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止「後手不能搶第一手」限制被繞過
- **前置條件**：Fixture「空棋局」
- **輸入**：小華送 {operationId: 新操作, gameId: 本局, turnNumber: 1, columnNumber: 1}。
- **觀測通道**：回應。命令完成後立即讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)，期間沒有其他請求。
- **預期輸出**：409，`code=WRONG_TURN`。
- **必須不變**：同一棋局的棋步與保存結果等於輸入前值。
- **預期 Red**：收到 200 且保存的棋步增加一手。
- **需求依據**：FR-005、US1-5

#### BE-16 錯回合或錯棋局不落子

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止「錯回合或錯棋局不落子」限制被繞過
- **前置條件**：Fixture「一手棋局」
- **輸入**：小華送 {operationId: 新操作, gameId: 本局, turnNumber: 1, columnNumber: 1}；另一組送 {operationId: 新操作, gameId: 另一合法 UUID, turnNumber: 2, columnNumber: 1}。
- **觀測通道**：回應。命令完成後立即讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)，期間沒有其他請求。
- **預期輸出**：409，`code=STALE_TURN`。
- **必須不變**：同一棋局的棋步與保存結果等於輸入前值。
- **預期 Red**：收到 200 且保存的棋步增加一手。
- **需求依據**：FR-005、US1-5

#### BE-17 欄位必須在一至七

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止「欄位必須在一至七」限制被繞過
- **前置條件**：Fixture「空棋局」
- **輸入**：小明各在新房送 {operationId: 新操作, gameId: 本局, turnNumber: 1, columnNumber: 0} 與 {operationId: 新操作, gameId: 本局, turnNumber: 1, columnNumber: 8}。
- **觀測通道**：回應。命令完成後立即讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)，期間沒有其他請求。
- **預期輸出**：400，`code=INVALID_COLUMN`。
- **必須不變**：同一棋局的棋步與保存結果等於輸入前值。
- **預期 Red**：收到 200 且保存的棋步增加一手。
- **需求依據**：FR-005、US1-5

#### BE-18 滿欄不落子

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止「滿欄不落子」限制被繞過
- **前置條件**：Fixture「空棋局」；雙方依序在第 3 欄各落 3 手，保存共 6 手
- **輸入**：小明送 {operationId: 新操作, gameId: 本局, turnNumber: 7, columnNumber: 3}。
- **觀測通道**：回應。命令完成後立即讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)，期間沒有其他請求。
- **預期輸出**：409，`code=COLUMN_FULL`。
- **必須不變**：同一棋局的棋步與保存結果等於輸入前值。
- **預期 Red**：收到 200 且保存的棋步增加一手。
- **需求依據**：FR-005、US1-5

#### BE-19 房外憑證不能落子

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止「房外憑證不能落子」限制被繞過
- **前置條件**：Fixture「空棋局」
- **輸入**：小美送 {operationId: 新操作, gameId: 本局, turnNumber: 1, columnNumber: 1}。
- **觀測通道**：回應。命令完成後立即讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)，期間沒有其他請求。
- **預期輸出**：403，`code=ROOM_FORBIDDEN`。
- **必須不變**：同一棋局的棋步與保存結果等於輸入前值。
- **預期 Red**：收到 200 且保存的棋步增加一手。
- **需求依據**：FR-016

#### BE-20 連四判勝並優先於滿盤和局

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止應判連四的棋步未判勝
- **前置條件**：Fixture「空棋局」
- **輸入**：各用新房，按環境段「欄序」連四組先送至倒數第 2 手，送各組最後一手。
- **觀測通道**：回應。命令完成後立即讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)，期間沒有其他請求。 各組首讀無其他寫入者，首讀限本案公開結果，FE-01 另驗雙頁直連四結果。
- **預期輸出**：200，`status=finished`、`result=connect_four`，勝方等於最後一手玩家；第 42 手組由小華獲勝；保存的結果、勝方及最後一手相同。
- **必須不變**：此前保存的棋步整段保持相同。
- **預期 Red**：第 42 手結果為 draw。
- **需求依據**：FR-006、US1-6

#### BE-21 終手收據與已存勝方一致

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame
- **意圖**：防止終手重送又裁定一次
- **前置條件**：Fixture「空棋局」；雙方先依序落 1,2,1,2,1,2。
- **輸入**：小明同時送兩份 {operationId: 同一新操作, gameId: 本局, turnNumber: 7, columnNumber: 1}。
- **觀測通道**：兩個回應；兩份完成後立即以 OnlineRoomStore.savedGame(roomId) 唯讀取證，禁止同步及其它操作至首讀完成。
- **預期輸出**：兩份 200，終手收據完全相同，result=connect_four、winnerMemberId 為小明；保存結果相同，只有第 7 手新增一顆。
- **必須不變**：前 6 手及 gameId 保持原值。
- **預期 Red**：兩份成功回應收據的 result 不同，或保存第 8 手。
- **需求依據**：FR-006、FR-016

#### BE-22 滿盤無連四判和局

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止第 42 手填滿後仍在行棋
- **前置條件**：Fixture「空棋局」；依「欄序」和局組提交前 41 手
- **輸入**：小華提交該組第 42 手 {operationId: 新操作, gameId: 本局, turnNumber: 42, columnNumber: 3}。
- **觀測通道**：回應。命令完成後立即讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)，期間沒有其他請求。
- **預期輸出**：200，`moveCount=42`、`result=draw`、`status=finished`，`winnerMemberId`、`currentMemberId`、`turnNumber` 為 null。保存同一棋局為 draw。
- **必須不變**：前 41 手的已存棋步保持不變。
- **預期 Red**：result 仍為 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-23 終局後新落子不覆判

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止「終局後新落子不覆判」限制被繞過
- **前置條件**：Fixture「七手直連四」
- **輸入**：小華送 {operationId: 新操作, gameId: 本局, turnNumber: 8, columnNumber: 3}。
- **觀測通道**：回應。命令完成後立即讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)，期間沒有其他請求。
- **預期輸出**：409，`code=GAME_FINISHED`。
- **必須不變**：同一棋局的棋步與保存結果等於輸入前值。
- **預期 Red**：收到 200 且保存的棋步增加一手。
- **需求依據**：FR-005、US1-5

#### BE-24 兩席等候房離開後清除準備

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止補位前沿用留下者的準備
- **前置條件**：Fixture「小明已準備」
- **輸入**：小華送 {operationId: 新操作} 離開。
- **觀測通道**：回應。命令完成後立即讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)，期間沒有其他請求。首讀後小美用原房碼加入，觀測此加入回應。
- **預期輸出**：離開回 200，首讀只剩小明且 ready=false；加入回 201，房間 ID 相同，成員恰好小明和小美，game=null。
- **必須不變**：小明的席位與 ID 不變。
- **預期 Red**：補位前讀到小明 ready=true。
- **需求依據**：FR-007、US1-7

#### BE-25 最後一席離開後關房

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止空房舊房碼仍可入房
- **前置條件**：Fixture「小明等候房」
- **輸入**：小明送 {operationId: 新操作} 離開；重送原離開操作，再由小美以新操作及舊房碼加入。
- **觀測通道**：回應；離開後先用 OnlineRoomStore.members(roomId) 讀空席，再觀察加入。
- **預期輸出**：離開成功，重送原收據且 room=null，已無成員；舊房碼加入 404 `ROOM_NOT_FOUND`。
- **必須不變**：重送的原離開收據相同。
- **預期 Red**：小美用舊房碼加入回 201。
- **需求依據**：FR-002、FR-007、FR-016、US1-7

#### FE-01 雙頁建房到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／O1、O2
- **意圖**：防止兩位玩家無法透過同一房間完成一局
- **前置條件**：環境段「雙頁」與「先手」。
- **輸入**：
  1. 小明選「線上雙人」，在「暱稱」填小明，按「建立房間」。
  2. 小華在另一頁選「線上雙人」，填小華及小明頁面的「房碼」，按「加入房間」。
  3. 兩人按「準備」，小華重送同一準備操作。
  4. 小明在可行棋第 1 欄落子，記下成功回應到小華看到新盤與回合的時間。
  5. 雙方按合法回合依次落第 2、1、2、1、2、1 欄。
- **觀測通道**：兩個前景頁面的房碼、棋盤格、手數、座位與可操作欄；第 1 手成功回應及對手畫面的同一單調計時。
- **預期輸出**：
  1. 小明得到非空房碼，看到「等待朋友加入」。
  2. 兩頁看到同一房碼、分別標識各自席位。
  3. 兩頁顯示同一空盤，手數 0，小明頁「輪到你了」，小華頁「等待對手落子」。
  4. 小華在 2 秒內看到第 1 欄底列紅棋、第 1 手與「輪到你了」；兩頁盤面相同，僅小華可落子。
  5. 第 2～6 手每次確認後兩頁同盤同手數且只開放新行棋者。第 7 手兩頁同時呈現已確認的同一結果「小明獲勝」，第 1 欄底部連 4 顆紅棋且鎖盤。
- **必須不變**：小明與小華的房碼和座位由步驟 2 起保持相同。
- **預期 Red**：第 7 手後一頁仍顯示輪到對手且可落子。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到舊狀態不回退

- **類型**：TDD Slice
- **介面／seam**：F2／雙頁棋盤狀態
- **意圖**：防止回應到達順序覆蓋較新的已確認狀態
- **前置條件**：Fixture「雙頁空盤」
- **輸入**：保留本房手數 0 的同步回應；讓小明投第 1 欄，先呈現手數 1 的快照，再立即交付舊回應；另一組交付不同房的快照。
- **觀測通道**：每次交付後立即看小華頁面的棋盤、手數與回合；首讀後才放行下一次同步。
- **預期輸出**：兩組均仍顯示同房手數 1、小華回合與第 1 欄底格紅棋。
- **必須不變**：1 手快照的房碼與席位保持相同。
- **預期 Red**：交付舊回應後立即看到手數 0。
- **需求依據**：FR-004、US1-4

#### FE-03 無法加入時顯示房況

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止加入失敗時用錯誤原因誤導第三人
- **前置條件**：Fixture「兩席等候房」及 Fixture「已關等候房」；另開小美獨立的線上入房頁。
- **輸入**：小美於獨立頁填暱稱小美與房碼後按「加入房間」；滿房組使用兩席等候房，以免先被棋局已開阻擋。
- **觀測通道**：小美頁的加入表單和提示。
- **預期輸出**：滿房看到「房間已滿」，已關房看到「找不到房間，或房碼已失效」。
- **必須不變**：仍停在加入表單，未取得席位。
- **預期 Red**：滿房時看見無效房碼提示。
- **需求依據**：FR-002、US1-2

#### FE-04 模式選單可進入同機雙人

- **類型**：TDD Slice
- **介面／seam**：F1／O5
- **意圖**：防止線上入口遮斷同機雙人對戰
- **前置條件**：環境段「雙頁」的一個新頁
- **輸入**：選「同機雙人」，依序按第 1、2 欄。
- **觀測通道**：同機棋盤與回合。
- **預期輸出**：依序確認第 1 欄底格紅棋與第 2 欄底格黃棋，紅黃輪替。
- **必須不變**：無。輸入前沒有本案可讀的既有狀態。
- **預期 Red**：第二手仍是紅棋。
- **需求依據**：FR-017、US1-8

#### FE-05 人機可交替行棋

- **類型**：TDD Slice
- **介面／seam**：F1／O5
- **意圖**：防止進入人機模式後電腦不走棋
- **前置條件**：環境段「雙頁」的一個新頁
- **輸入**：選「人機對戰」，在人類回合按第 3 欄。
- **觀測通道**：玩家、電腦席位，棋盤與回合操作。
- **預期輸出**：電腦回合停用輸入；電腦合法增加一棋後才回到可操作的人類回合。電腦欄位不限定。
- **必須不變**：人類第 3 欄底格的棋保留。
- **預期 Red**：玩家落子後無電腦棋。
- **需求依據**：FR-017、US1-8

#### FE-06 線上棋盤使用規劃的桌遊配色

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上畫面
- **意圖**：防止線上桌遊畫面失去指定識別
- **前置條件**：Fixture「雙頁空盤」
- **輸入**：小明、第 1 欄；小華、第 2 欄，各按一次。
- **觀測通道**：棋盤與頁面渲染樣式。
- **預期輸出**：背景 #0B1630、棋盤 #15294B、紅棋 #F76472、黃棋 #FFD15C；字體堆疊為 system-ui, -apple-system, BlinkMacSystemFont, sans-serif，席位可讀。
- **必須不變**：原房碼在兩頁均相同。
- **預期 Red**：兩顆棋以同色呈現。
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局（開發順序 2）

- **Independent Test**：由 FE-07 驗證。

#### DB-03 獨立同步只更新有效原席

- **類型**：TDD Slice
- **介面／seam**：D3／OnlineRoomStore.sync、members
- **意圖**：防止同步替另一席續期
- **前置條件**：Fixture「Store 一手棋局」
- **輸入**：在 T0+4 秒以小華的 tokenHash 呼叫 sync(roomId, tokenHash, Clock)。
- **觀測通道**：命令完成或拒絕返回後，先由獨立連線讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)，再允許其他命令。
- **預期輸出**：小華最後在線為 T0+4 秒。
- **必須不變**：小明仍 T0；棋局與棋步等於輸入前。
- **預期 Red**：小明的最後在線也成為 T0+4 秒。
- **需求依據**：FR-010、FR-015

#### DB-04 定時評估提交應有逾時結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms、savedGame、members
- **意圖**：防止主動定時評估漏存逾時裁定
- **前置條件**：Fixture「Store 分時在線」
- **輸入**：在 T0+30 秒呼叫 assessRooms(Clock)。各用新房驗小華於 +26 秒同步、+20 秒同步、雙方均 T0；用 +29.999 秒保留邊界對照。
- **觀測通道**：命令完成或拒絕返回後，先由獨立連線讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)，再允許其他命令。
- **預期輸出**：+30 秒且小華最後 +26 時保存 timeout、小華勝；最後 +20 時保持 in_progress、無勝方；均 T0 時保存 void、無勝方；+29.999 保持 in_progress。
- **必須不變**：已存第 1 手 (1,1)、棋局 ID、先手不變。除合約允許續期的 sync 及已釋離的席位外，最後在線值等於輸入前。
- **預期 Red**：+30 秒、小華最後 +26，保存仍是 in_progress。
- **需求依據**：FR-010、FR-015

#### DB-05 獨立落子拒絕仍保存逾時裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止落子拒絕時一併回滾已生效的逾時裁定
- **前置條件**：Fixture「Store 分時在線」
- **輸入**：時鐘 T0+30 秒。以本局 ID、回合 2、欄 2、各組的新 operationId 與對應原請求摘要呼叫 play。小明 T0、小華 +26，小華提交；另組小華 T0、小明 +26，仍由小華提交；雙 T0 仍由小華提交；小華 T0、小明 +20 的對照由小華提交。
- **觀測通道**：命令完成或拒絕返回後，先由獨立連線讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)，再允許其他命令。
- **預期輸出**：落子全部被拒。保存結果依序是 timeout 小華勝、timeout 小明勝、void 無勝方、in_progress 無勝方。
- **必須不變**：已存第 1 手 (1,1)、棋局 ID、先手不變。除合約允許續期的 sync 及已釋離的席位外，最後在線值等於輸入前。
- **預期 Red**：拒絕已返回，第一或第二組首讀仍為 in_progress。
- **需求依據**：FR-005、FR-010、FR-015

#### DB-06 獨立離開先保存應有逾時裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止離開把同一時刻已應生效的逾時改成認輸
- **前置條件**：Fixture「Store 分時在線」
- **輸入**：時鐘 T0+30 秒，以原 tokenHash、新操作 ID、原請求摘要與該 Clock 呼叫 leave。小明 T0、小華 +26 時，分新房由在線小華與到期小明各送一次；另兩房用雙 T0、小明 T0 且小華 +20，由小明送。
- **觀測通道**：命令完成或拒絕返回後，先由獨立連線讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)，再允許其他命令。
- **預期輸出**：前兩組皆保存 timeout、小華勝；到期小明請求遭拒。第三組 void、無勝方；第四組留 in_progress、無勝方。拒絕組的發起者席位仍能唯讀查到。
- **必須不變**：已存第 1 手 (1,1)、棋局 ID、先手不變。除合約允許續期的 sync 及已釋離的席位外，最後在線值等於輸入前。
- **預期 Red**：在線小華離開後保存 resignation 且小明勝。
- **需求依據**：FR-008、FR-010、FR-015

#### DB-07 到期同步無法續期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止過期返回在對手倒數期間重設期限
- **前置條件**：Fixture「Store 分時在線」；小明最後 T0，小華最後 T0+20
- **輸入**：於 T0+30 由小明以原 tokenHash 同步，完成後首讀，再於 +50 用各組獨立房讓小華提交同步（到期組）或於 +49.999 提交同步（未到期組）。
- **觀測通道**：命令完成或拒絕返回後，先由獨立連線讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)，再允許其他命令。
- **預期輸出**：首讀時小明仍 T0，棋局仍 in_progress；+50 達界時保存 void、無勝方，+49.999 時保存 timeout、小華勝。
- **必須不變**：首讀兩席與兩人的時間保持原值。棋步始終是第 1 手 (1,1)。
- **預期 Red**：首次同步後小明變成 T0+30，導致 +50 無法作廢。
- **需求依據**：FR-010、US2-4

#### BE-26 原憑證續局且房碼不能接管

- **類型**：TDD Slice
- **介面／seam**：B1、B3／POST /api/online/rooms/join、POST /api/online/rooms/{roomId}/sync
- **意圖**：防止持房碼者替代離線原席
- **前置條件**：環境段「HTTP 時序」；Fixture「一手棋局」，於 T0+6 秒保留小華原憑證
- **輸入**：小美以原房碼、新操作 ID、暱稱小美送加入及以小美憑證送同步；首讀後小華用原憑證向同一房同步，小明保持在線。
- **觀測通道**：兩角色回應、首次有效操作前後的 OnlineRoomStore.members(roomId) 與 OnlineRoomStore.savedGame(roomId)。
- **預期輸出**：小美加入拒絕、同步 403 `ROOM_FORBIDDEN`，回應無棋局或訊息。小華同步回 200，`youMemberId` 等於小華原 ID，棋盤與出手序回到最後確認的第 1 手及小華第 2 手。
- **必須不變**：小美請求前後兩席與棋步不變。
- **預期 Red**：小美回應帶小華原 ID 或棋局快照。
- **需求依據**：FR-011、FR-016、US2-3

#### BE-27 5 秒門檻切換成等待重連

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止暫離門檻漏掉恰好 5 秒
- **前置條件**：環境段「HTTP 時序」；Fixture「分時在線的棋局」；小明最後 T0，小華於 T0+4 同步
- **輸入**：在各新房於 T0+4.999 或 +5 由小華同步，另一房 +5.001 同樣執行。
- **觀測通道**：同一同步回應及首讀 OnlineRoomStore.members(roomId)。
- **預期輸出**：+4.999 顯示 playing、小明 online；+5 及 +5.001 為 paused、小明 away。
- **必須不變**：小明最後在線 T0；棋步、結果及兩席識別不變。
- **預期 Red**：+5 秒回應仍是 playing。
- **需求依據**：FR-009、US2-2

#### BE-28 等待重連時拒絕在線者落子

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止暫停時接受仍在線且輪到者的合法手
- **前置條件**：環境段「HTTP 時序」；Fixture「分時在線的棋局」；小明最後 T0，小華 +4，現在 +5
- **輸入**：小華送 {operationId: 新操作, gameId: 本局, turnNumber: 2, columnNumber: 2}。
- **觀測通道**：回應。命令完成後立即讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)，期間沒有其他請求。
- **預期輸出**：409 `GAME_PAUSED`，沒有第 2 手。
- **必須不變**：已存第 1 手 (1,1)、棋局 ID、先手不變。除合約允許續期的 sync 及已釋離的席位外，最後在線值等於輸入前。
- **預期 Red**：回 200，第 2 手落在第 2 欄。
- **需求依據**：FR-005、FR-009、US2-2

#### BE-29 服務重啟仍可續局

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止重啟遺失原席或已確認的棋局
- **前置條件**：環境段「HTTP 時序」；Fixture「分時在線的棋局」；小華最後 T0，小明於 +26 同步，現在 +29.999
- **輸入**：停 HTTP 並用原資料庫啟動，在無其它請求下由小華以原憑證向本房同步。
- **觀測通道**：重啟前保存值與重啟後同步回應，首讀 OnlineRoomStore.members(roomId)。
- **預期輸出**：200，原 roomId、gameId、youMemberId 與兩席相符；棋盤底列第 1 欄是小明、`moveCount=1`、`turnNumber=2`、currentMemberId 小華，playing/in_progress，無勝方。
- **必須不變**：服務重啟前已確認的房碼與棋步保持相同。
- **預期 Red**：回 200 但 game.id 不同或 moveCount=0。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-30 主動離開保存對手獲勝

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止仍有資格的成員主動離開後棋局無勝負
- **前置條件**：環境段「HTTP 時序」；Fixture「分時在線的棋局」
- **輸入**：用新房分別在 +2（兩席在線）及 +6（小明 +4、小華 T0 已暫離）以小華送 {operationId: 新操作}；各於首讀後重送原 leave。
- **觀測通道**：回應。命令完成後立即讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)，期間沒有其他請求。首讀完成後才觀測重送收據。
- **預期輸出**：200，保存 resignation、小明勝；小華已離席；重送回原收據、room=null。
- **必須不變**：原第 1 手、小明最後在線與原座位相同。
- **預期 Red**：首讀仍 in_progress。
- **需求依據**：FR-008、FR-016、US2-1

#### BE-31 同步在期限到達時保存正確結果

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止同步以返回時間覆蓋已生效的逾時
- **前置條件**：環境段「HTTP 時序」；Fixture「分時在線的棋局」
- **輸入**：固定小華為當前行棋者；各新房在 +30 由指定原席送同步：小明 T0、小華 +26 時由小明送；小華 T0、小明 +26 時由小華送；兩人皆 T0 時由小華送；小明 T0、小華 +20 時先由小明送，首讀後小華於 +49.999 送；同前提另一房小華於 +50 送。
- **觀測通道**：回應。命令完成後立即讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)，期間沒有其他請求。
- **預期輸出**：各首個 200 快照依序為 finished/timeout 小華勝、finished/timeout 小明勝、finished/void 無勝方、paused/in_progress、paused/in_progress。末兩組隨後分別保存 timeout 小華勝、void 無勝方。所有已逾期呼叫者 `canAct=false`。
- **必須不變**：已存第 1 手 (1,1)、棋局 ID、先手不變。除合約允許續期的 sync 及已釋離的席位外，最後在線值等於輸入前。
- **預期 Red**：小明到期送同步卻取得 canAct=true，或到 +50 仍未保存 void。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-32 到期落子拒絕先於新棋步

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止逾時生效後接受合法棋型的第 2 手
- **前置條件**：環境段「HTTP 時序」；Fixture「分時在線的棋局」
- **輸入**：重跑 DB-05 的角色與時序組合，小華各送 {operationId: 新操作, gameId: 本局, turnNumber: 2, columnNumber: 2}。另組小明 T0、小華 +20，+30 時由仍有期限但離線的小華送同一步。
- **觀測通道**：回應。命令完成後立即讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)，期間沒有其他請求。
- **預期輸出**：全部拒絕。與 DB-05 同組保存相同 result/winner；最後一組保存 in_progress、無勝方，等待小華用同步返回。排程隔離未證實時，HTTP 只斷言拒絕、不可增手及可見裁定，歸因採 DB-05。
- **必須不變**：已存第 1 手 (1,1)、棋局 ID、先手不變。除合約允許續期的 sync 及已釋離的席位外，最後在線值等於輸入前。
- **預期 Red**：第 2 手被接受，或有可證隔離時拒絕已返回但保存尚未裁定。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-33 到期時離開保留應有裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2／POST /api/online/rooms/{roomId}/leave、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止已生效的逾時被主動離開改判
- **前置條件**：環境段「HTTP 時序」；Fixture「分時在線的棋局」
- **輸入**：重跑 DB-06 的角色與時序組合，並以對應的原憑證送 {operationId: 新操作}。另用已確認七手直連四的棋局由小明送同一類請求。
- **觀測通道**：回應。命令完成後立即讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)，期間沒有其他請求。
- **預期輸出**：保存的結果、勝方與 DB-06 同組一致。到期本人拒絕且座位仍保留；在線尚有資格者離開的結果仍為 timeout、小華勝。已確認連四組仍是 connect_four、小明勝。
- **必須不變**：已存第 1 手 (1,1)、棋局 ID、先手不變。除合約允許續期的 sync 及已釋離的席位外，最後在線值等於輸入前。
- **預期 Red**：在線小華離開後，小明被記成認輸的勝方。
- **需求依據**：FR-008、FR-010、FR-016

#### BE-34 落子不更新最後在線

- **類型**：TDD Slice
- **介面／seam**：B2、D3／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.members(roomId)
- **意圖**：防止合法落子替發起者續期
- **前置條件**：環境段「HTTP 時序」；Fixture「一手棋局」；最後在線都為 T0
- **輸入**：原輪到的小華於 T0+2 秒送 {operationId: 新操作, gameId: 本局, turnNumber: 2, columnNumber: 2}。
- **觀測通道**：回應。命令完成後立即讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)，期間沒有其他請求。
- **預期輸出**：200 且保存第 2 手。
- **必須不變**：兩席最後在線仍是 T0；第 1 手維持 (1,1)。
- **預期 Red**：回 200 但小華最後在線成為 T0+2。
- **需求依據**：FR-010

#### FE-07 隔離原頁後返回及到期

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3、B3／等待與續局
- **意圖**：防止盤面在斷線、返回和逾時流程中失去原棋局
- **前置條件**：Fixture「雙頁一手棋局」；每組獨立，時序見環境段「雙頁時序」。
- **輸入**：
  1. 在三間獨立新房各確認小明第 1 手，隔離小華，讓小明維持同步。在小華 T0+5 觀察小明，嘗試落第 2 欄。
  2. 第一房於小華尚未到期的 +29.999 恢復連線並重整原頁，先確認其首次同步回應。
  3. 第二房維持小華隔離到 +30，再讓其原頁讀取結果；小明保持在線。
  4. 第三房兩頁在 T0 後皆無同步，推到 +30，讓兩原頁重新連線。
- **觀測通道**：兩頁公開畫面，並讀小華第一次有效恢復的 HTTP 快照。
- **預期輸出**：
  1. 小明看到「等待重連」，棋盤鎖定，第 1 欄底格仍為小明。
  2. 兩頁同房，原席位恢復，第 1 手及輪到小華相同。
  3. 兩頁看到「小明獲勝。對手重連已逾時」且棋盤鎖定，小華回來不改裁定。
  4. 兩頁看到「對局作廢。雙方重連均已逾時」，棋盤鎖定。
- **必須不變**：各組原本第 1 手保持於第 1 欄底列。
- **預期 Red**：逾期的小華返回後出現「輪到你了」並可落子。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-08 主動離開顯示對手勝

- **類型**：TDD Slice
- **介面／seam**：F3／離開房間
- **意圖**：防止玩家認輸後對手畫面未鎖盤
- **前置條件**：Fixture「雙頁一手棋局」
- **輸入**：小明按「離開房間」，確認「離開將判為認輸」。
- **觀測通道**：小華棋盤與畫面結果。
- **預期輸出**：小華看到「小華獲勝。小明已認輸」，所有行棋欄停用。
- **必須不變**：最後確認的第 1 欄底格仍是小明。
- **預期 Red**：小華仍看到可落子棋盤。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **Independent Test**：由 FE-09 驗證。

#### BE-35 合法訊息由兩席讀回

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止發送確認後只在本地頁面出現
- **前置條件**：環境段「HTTP 時序」；Fixture「一手棋局」；現為 T0+2 秒
- **輸入**：小明送 {operationId: 新操作, messageText: "好"}，發送完成後小明與小華分別讀取。另從兩席等候房及七手直連四房重跑。
- **觀測通道**：發送回應，然後立即由合法席位呼叫 GET /api/online/rooms/{roomId}/messages，並讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)。期間不做同步或其他寫入。
- **預期輸出**：200，兩席皆只讀到一筆相同訊息，內容「好」、senderMemberId 為小明、nickname「小明」、sequenceNumber=1。
- **必須不變**：保存的棋步、結果及兩席最後在線等於輸入前。
- **預期 Red**：收據成功但小華讀到零筆，或讀到不同的發訊者。
- **需求依據**：FR-012、FR-015

#### BE-36 訊息依原順序跨重啟

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止重啟改變已確認訊息的序次
- **前置條件**：環境段「HTTP 時序」；Fixture「房內已有訊息」
- **輸入**：小華送 {operationId: 新操作, messageText: "換你"}。在回 200 後先用兩席各讀一次。停服務並以同一資料庫重啟，讓兩席以原憑證各讀一次。
- **觀測通道**：發送回應，然後立即由合法席位呼叫 GET /api/online/rooms/{roomId}/messages，並讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)。期間不做同步或其他寫入。重啟前後各讀，先 GET 再做任何同步。
- **預期輸出**：兩次讀取的清單均依序為小明第 1 則「好」、小華第 2 則「換你」。
- **必須不變**：保存的棋步、結果及兩席最後在線等於輸入前。第 1 則的序號、發訊者與內容保持原值。
- **預期 Red**：重啟後清單反向或遺失第 2 則。
- **需求依據**：FR-012、FR-015、US3-1

#### BE-37 訊息編碼依 Unicode 碼位計數

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止把可接受的 100 個 Unicode 碼位判成超限
- **前置條件**：環境段「HTTP 時序」；Fixture「一手棋局」
- **輸入**：小明在獨立各房送 {operationId: 新操作, messageText: `😀` 重複 99 或 100 次}。
- **觀測通道**：發送回應，然後立即由合法席位呼叫 GET /api/online/rooms/{roomId}/messages，並讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)。期間不做同步或其他寫入。
- **預期輸出**：兩組皆 200，兩席讀回和各自輸入完全相同的單筆字串。
- **必須不變**：保存的棋步、結果及兩席最後在線等於輸入前。
- **預期 Red**：100 個 😀 回 400 MESSAGE_TOO_LONG。
- **需求依據**：FR-012、FR-013

#### BE-38 純空白訊息拒絕

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止「純空白訊息拒絕」時留下額外訊息
- **前置條件**：環境段「HTTP 時序」；Fixture「房內已有訊息」
- **輸入**：小華送 {operationId: 新操作, messageText: 兩個半形空格}。
- **觀測通道**：發送回應，然後立即由合法席位呼叫 GET /api/online/rooms/{roomId}/messages，並讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)。期間不做同步或其他寫入。
- **預期輸出**：400，code 為 MESSAGE_BLANK。
- **必須不變**：保存的棋步、結果及兩席最後在線等於輸入前。訊息清單仍只有第 1 則「好」。
- **預期 Red**：回應顯示拒絕但 GET 多出第 2 則。
- **需求依據**：FR-013、US3-2

#### BE-39 超過 100 碼位拒絕

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止「超過 100 碼位拒絕」時留下額外訊息
- **前置條件**：環境段「HTTP 時序」；Fixture「房內已有訊息」
- **輸入**：小華送 {operationId: 新操作, messageText: `好` 重複 101 次；另一組 `😀` 重複 101 次}。
- **觀測通道**：發送回應，然後立即由合法席位呼叫 GET /api/online/rooms/{roomId}/messages，並讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)。期間不做同步或其他寫入。
- **預期輸出**：400，code 為 MESSAGE_TOO_LONG。
- **必須不變**：保存的棋步、結果及兩席最後在線等於輸入前。訊息清單仍只有第 1 則「好」。
- **預期 Red**：回應顯示拒絕但 GET 多出第 2 則。
- **需求依據**：FR-013、US3-2

#### BE-40 房外不能讀訊息

- **類型**：TDD Slice
- **介面／seam**：B4／GET /api/online/rooms/{roomId}/messages
- **意圖**：防止持房碼者讀到其他房訊息
- **前置條件**：環境段「HTTP 時序」；Fixture「房內已有訊息」
- **輸入**：小美只持有本房房碼，以自己的 Bearer 呼叫 GET；另一組小美已在別房，再用別房憑證嘗試。
- **觀測通道**：小美的 GET 回應，合法席位於事後的唯讀 GET。
- **預期輸出**：403 `ROOM_FORBIDDEN`，回應零筆房內訊息。
- **必須不變**：合法席位仍讀到原第 1 則「好」。
- **預期 Red**：拒絕回應本體仍含原房的 Message 物件。
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### BE-41 房外不能寫訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止房外請求更動原房聊天
- **前置條件**：環境段「HTTP 時序」；Fixture「房內已有訊息」
- **輸入**：小美以房外憑證送 {operationId: 新操作, messageText: "我在外面"}。
- **觀測通道**：發送回應，然後立即由合法席位呼叫 GET /api/online/rooms/{roomId}/messages，並讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)。期間不做同步或其他寫入。
- **預期輸出**：403 `ROOM_FORBIDDEN`，無 RoomSnapshot 或 Message 資料。
- **必須不變**：保存的棋步、結果及兩席最後在線等於輸入前。仍只有第 1 則「好」。
- **預期 Red**：拒絕回應之後合法 GET 讀到「我在外面」。
- **需求依據**：FR-013、FR-016、US3-2

#### BE-42 同一訊息操作只保存一次

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止重送保留原收據卻多存一則訊息
- **前置條件**：環境段「HTTP 時序」；Fixture「房內已有訊息」
- **輸入**：小華同時送兩份 {operationId: 同一新操作, messageText: "換你"}；另一房遺失首次已提交回應，按原請求重送。
- **觀測通道**：發送回應，然後立即由合法席位呼叫 GET /api/online/rooms/{roomId}/messages，並讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)。期間不做同步或其他寫入。
- **預期輸出**：兩份 200 原收據相同，第 2 則恰好一筆且為小華的「換你」。
- **必須不變**：保存的棋步、結果及兩席最後在線等於輸入前。第 1 則內容及序號相同。
- **預期 Red**：兩份回應收據相同但清單多出第 3 則「換你」。
- **需求依據**：FR-016

#### BE-43 兩人同時發送取得各自序號

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止競爭發送覆蓋其中一筆
- **前置條件**：環境段「HTTP 時序」；Fixture「房內已有訊息」
- **輸入**：小明、小華各以新 operationId 同時送 "再一手" 與 "換你"。
- **觀測通道**：發送回應，然後立即由合法席位呼叫 GET /api/online/rooms/{roomId}/messages，並讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)。期間不做同步或其他寫入。
- **預期輸出**：兩份 200 各有不同序號，恰好為 2、3。兩席清單完全相同，依序號 1、2、3 排列，後兩筆各對應一份收據。
- **必須不變**：保存的棋步、結果及兩席最後在線等於輸入前。原第 1 則不變。
- **預期 Red**：兩份回應序號都為 2，或只讀出其中一筆。
- **需求依據**：FR-012、FR-016

#### BE-44 讀取訊息不更新在線

- **類型**：TDD Slice
- **介面／seam**：B4、D3／GET /api/online/rooms/{roomId}/messages、OnlineRoomStore.members(roomId)
- **意圖**：防止 GET 變成重連操作
- **前置條件**：環境段「HTTP 時序」；Fixture「房內已有訊息」
- **輸入**：於 +4 秒由小華原憑證讀取；另組 +6 秒同樣讀取。
- **觀測通道**：回應及當次讀取後立即讀 OnlineRoomStore.members(roomId) 與 OnlineRoomStore.savedGame(roomId)。
- **預期輸出**：回 200 並讀得原第 1 則。
- **必須不變**：保存的棋步、結果及兩席最後在線等於輸入前。
- **預期 Red**：小華 lastSeenAt 成為 GET 時點。
- **需求依據**：FR-010、FR-012

#### BE-45 到期時發送應保存已生效的逾時

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages、OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **意圖**：防止發送返回後還要靠其他命令完成到期裁定
- **前置條件**：環境段「HTTP 時序」；Fixture「分時在線的棋局」；各房留空聊天
- **輸入**：在 T0+30 以小華送 {operationId: 新操作, messageText: "換你"}；情境分別是小華 +26 小明 T0、小華 T0 小明 +26、小華與小明皆 T0、小華 T0 小明 +20。最後一組另做小明（仍有期限但暫離）發送；首讀後才於 +49.999 由小明同步返回。
- **觀測通道**：發送返回後立即由新連線唯讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)；以仍具會籍的原身分讀 GET /api/online/rooms/{roomId}/messages，禁止 POST sync 直到首讀完成。
- **預期輸出**：在線小華組保存 timeout 小華勝且恰好一則「換你」；到期小華、在線小明組保存 timeout 小明勝且發送 403；雙到期保存 void、發送 403；本人已到期而對手尚離線組保持 in_progress、發送 403；尚有期限小明發送後仍保持 in_progress 與原最後在線，於 +49.999 同步返回後才可保存 timeout 小明勝。各拒絕不留訊息。
- **必須不變**：原棋局、第 1 手、先手與所有在線時間等於輸入前（最後一組的後續同步可更新小明時間）。
- **預期 Red**：有可證隔離時，逾時小華收到 403 但首讀仍 in_progress；即使無隔離，拒絕後多一則訊息也會失敗。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-46 正常發送不把暫離者報到

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止未到期的發送替本人更新重連期限
- **前置條件**：環境段「HTTP 時序」；Fixture「房內已有訊息」；小明最後 +4，小華最後 T0，現在 +5
- **輸入**：小華送 {operationId: 新操作, messageText: "換你"}；完成後在 +5 讀取保存狀態，首讀後由小明同步觀測房況。
- **觀測通道**：發送回應，然後立即由合法席位呼叫 GET /api/online/rooms/{roomId}/messages，並讀 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)。期間不做同步或其他寫入。首讀後的小明同步快照。
- **預期輸出**：訊息只確認一次。後續小明同步仍看到 paused、小華 away。
- **必須不變**：小華最後在線仍為 T0，原棋步與結果不變。
- **預期 Red**：小華最後在線變成 +5，後續顯示 playing。
- **需求依據**：FR-010、FR-012

#### FE-09 雙頁聊天後原頁重整

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／O4 與原頁恢復
- **意圖**：防止原頁重整遺失房內訊息或其順序
- **前置條件**：Fixture「雙頁一手棋局」；另開房外小美的獨立頁。
- **輸入**：
  1. 小明在聊天輸入「好」並傳送。
  2. 小華輸入「換你」並傳送。
  3. 在有效重連期限內重整小華原頁。
  4. 小美用獨立分頁，僅持房碼，嘗試讀同房訊息。
- **觀測通道**：三頁的房碼、同房聊天列表與棋盤；小美頁讀取回應。
- **預期輸出**：
  1. 同房兩頁都顯示一則小明「好」。
  2. 兩頁依序顯示小明「好」、小華「換你」。
  3. 小華回到同一房、同一席，第 1 手位置與小華行第 2 手保持，兩頁訊息列表完全相同。
  4. 小美頁看見零條房內訊息，讀取回應拒絕並無 Message。
- **必須不變**：棋盤上小明第 1 欄的棋及小華行第二手不變。
- **預期 Red**：重整後「換你」排在「好」之前。
- **需求依據**：FR-011、FR-012、FR-013、FR-015、SC-004、SC-005、US3-1

#### FE-10 標記符號以文字顯示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天呈現
- **意圖**：防止聊天把字面標記解讀為 HTML
- **前置條件**：Fixture「雙頁一手棋局」
- **輸入**：小明在聊天輸入 `<b>將軍</b>` 並傳送。
- **觀測通道**：小華頁的聊天逐字文字與渲染元素。
- **預期輸出**：單則訊息的文字恰好是 `<b>將軍</b>`，沒有由輸入產生的 b 元素。
- **必須不變**：棋盤與輪替保持相同。
- **預期 Red**：只看到粗體「將軍」。
- **需求依據**：FR-014、US3-3

#### FE-11 無效內容顯示正確的聊天提示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天回饋
- **意圖**：防止拒絕無效內容時丟失原訊息列表
- **前置條件**：Fixture「雙頁一手棋局」；小明先發送「好」
- **輸入**：小華在各自新房填兩個空格或 101 個「好」並傳送。
- **觀測通道**：小華頁提示、輸入框和兩頁的訊息。
- **預期輸出**：分別顯示「請輸入訊息」與「訊息最多 100 字」，保留輸入草稿。
- **必須不變**：兩頁仍僅有小明「好」，棋盤與輪替相同。
- **預期 Red**：提示顯示後，原本小明「好」消失。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機前景雙頁，確認落子到對手顯示該手及新回合不超過 2 秒 | Acceptance Journey | FE-01 | 規格給單次門檻，可直接斷言，同時驗 SC-002 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | BE-01、BE-03、FE-01 |
| FR-002 | US1 | BE-05、BE-06、BE-25、FE-03 |
| FR-003 | US1 | BE-09、BE-10、FE-01 |
| FR-004 | US1 | BE-12、FE-01、FE-02 |
| FR-005 | US1、US2 | BE-11、BE-12、BE-14、BE-15、BE-16、BE-17、BE-18、BE-23、FE-01、DB-05、BE-28、BE-32 |
| FR-006 | US1 | BE-20、BE-21、BE-22、FE-01 |
| FR-007 | US1 | BE-24、BE-25 |
| FR-008 | US2 | DB-06、BE-30、BE-33、FE-08 |
| FR-009 | US2 | BE-27、BE-28、FE-07 |
| FR-010 | US2、US3 | DB-03、DB-04、DB-05、DB-06、DB-07、BE-29、BE-31、BE-32、BE-33、BE-34、FE-07、BE-44、BE-45、BE-46 |
| FR-011 | US2、US3 | BE-26、BE-29、FE-07、FE-09 |
| FR-012 | US3 | BE-35、BE-36、BE-37、BE-43、BE-44、BE-45、BE-46、FE-09 |
| FR-013 | US3 | BE-37、BE-38、BE-39、BE-40、BE-41、FE-09、FE-11 |
| FR-014 | US3 | FE-10 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、DB-04、DB-05、DB-06、BE-29、BE-31、FE-07、BE-35、BE-36、BE-45、FE-09 |
| FR-016 | US1、US2、US3 | BE-02、BE-04、BE-05、BE-07、BE-08、BE-10、BE-13、BE-14、BE-19、BE-21、BE-25、BE-26、BE-30、BE-33、BE-40、BE-41、BE-42、BE-43、BE-45 |
| FR-017 | US1 | FE-04、FE-05 |
| FR-018 | US1 | FE-06 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-13 |
| SC-004 | US3 | FE-09 |
| SC-005 | US3 | BE-40、FE-09 |

- 只由畫面驗證的 FR-014、FR-017、FR-018、NFR-001、SC-001、SC-002 涉及文字渲染、模式入口、真雙頁或呈現時間，後端測試沒有這些輸出。後端同時驗證 FR-006 棋局規則及 FR-012 訊息字面值。
- FR-007、FR-016 和 SC-003 的席位釋放、收據及同提交交易由後端驗證。畫面無法穩定製造同一操作的競爭，也沒有永久收據的唯讀欄位。FE-01 仍驗真實的重送準備、兩頁狀態與流程接線。
- FR-001～FR-006、FR-008～FR-013、FR-015、SC-004 與 SC-005 依案例比對各組可觀察結果。跨故事驗收 1 的棋局結果、原席與聊天分別見 BE-20、BE-29、FE-09、BE-36。跨故事驗收 2 的准入、準備、落子、離開、發訊，分別見 BE-04～BE-05、BE-08、BE-10、BE-13～BE-14、BE-21、BE-19、BE-25、BE-30、BE-40～BE-43。

## 風險與未涵蓋

- **業務裁定與拒絕同時生效**。FR-005 的非法落子不改棋步或手數，OpenAPI playMove 明示結果仍適用 FR-010，合約全域第 11 行要求在回應前保存應有裁定，即使拒絕。逾期時拒絕與結果保存需各自斷言。尚可返回但未在線的對手保持等待，只有 sync 使原身分報到。FR-008 的認輸與已到期才提交的 leave 由 OpenAPI leaveRoom 及全域終局規則決定。
- **HTTP 的定時評估與寫入來源**。參考環境的 startHttp 啟用 online，參考排程每秒可執行 assessRooms。注入 Clock 可鎖時點，無現有證據顯示可排除排程或觀察其實際提交次序。BE-31～BE-33、BE-45 能驗可見裁定及操作副作用；單靠這些 HTTP 快照或首次唯讀仍無法識別誰先裁定。DB-04～DB-07 以獨立 Store 驗定時評估、落子、離開、同步的角色時序及持久化，實際 Bearer 及端到端仍由原 HTTP／畫面保護。聊天無等價獨立入口，BE-45 尚不能證明發送交易本身保存裁定；須有可證的排程隔離或寫入來源及順序證據。實作驗證前，Store 宣告只代表規劃能力；若接線無法維持授權、拒絕時提交或隔離，對應結果歸因保持未覆蓋。
- **中途資料存取錯誤**。操作收據、棋步、結果與訊息需要一致提交。BE-13、BE-14、BE-42 涵蓋可觀察的正常並發與遺失回應後重送。計畫沒有證據能在目標交易指定步驟可靠注入儲存錯誤。多步部分失敗和定時評估失敗後的回滾／重試歸因，待公開可控制故障點或可驗的交易事件後補驗。
- **同機或人機既有細節**。供應資料支持模式可用、基本落子輪替與人機可遊玩。人機策略優先序、精準走棋欄位和既有模式完整回歸缺少對照資料，FE-04、FE-05 只斷言已定義的公開規則。
- **用戶端真正網路條件**。2 秒門檻只在規格指定的本機條件量測。WAN 延遲、背景分頁、壓力分布與先手抽籤比例未列為該門檻。業務時鐘及隔離需於實作後驗證，本文沒有執行產品測試。
