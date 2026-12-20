# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`project/specs/001-connect-four-online` 內的 `spec.md`、`plan.md`、`techstack.md`、`research.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`。參考宣告及能力證據位於 `project/reference/connect-four`。本文的來源檔名以功能目錄為基準。
- **不納入**：
  - 對戰技能、公開配對、會員、排行、線上再戰、單方重開、跨裝置接管及歷史清單依 spec.md 排除。FR、NFR、SC 皆有對應案例。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 先驗證房間、原席及棋局。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 續局需要可信的已確認棋步及原席。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 需要同一房間與席位，也需依照原席的到期權限及重連狀態。 |

- 資料庫案例使用 store 已驗證的公開操作，HTTP 及頁面案例以之前通過的操作重建各自資料。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `ui/plan.md` §3–5 O1/O5 | US1 | 前端畫面 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `ui/plan.md` §2–5 O2 | US1、US2 | 前端畫面 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `ui/plan.md` §3–5 O3 | US2 | 前端畫面 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `ui/plan.md` §3–5 O4 | US3 | 前端畫面 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `contracts/openapi.yaml` createRoom、joinRoom、markReady | US1、US2 | 後端與資料 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `contracts/openapi.yaml` playMove | US1、US2 | 後端與資料 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `contracts/openapi.yaml` syncRoom、leaveRoom | US1、US2、US3 | 後端與資料 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `contracts/openapi.yaml` sendMessage、listMessages | US3 | 後端與資料 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d1_room_membership | US1、US2、US3 | 後端與資料 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d2_game | US1、US2 | 後端與資料 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d3_presence | US2、US3 | 後端與資料 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d4_messages | US3 | 後端與資料 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端與資料 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL 及 JaCoCo | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面 | F1、F2、F3、F4 | Playwright Chromium 雙頁整合及瀏覽器驗證 | `npm --prefix connect-four/frontend run test:e2e` |

測試命令依 research.md §4，由 `project` 執行。D4 的目前公開驗證由 B4 的 HTTP 查詢及重啟覆蓋。 BT 前綴僅延續 US2 的後端案例排序。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam | 介面 | 能抓到 | 抓不到 |
| ---- | ---- | ---- | ---- |
| 模式選單、表單、準備、棋盤、各欄按鈕 | F1、F2 | 雙頁與本機模式、畫面狀態、舊回應倒退及同步速度 | 提交方及資料表唯一約束 |
| 離房與原頁重整、聊天輸入與清單 | F3、F4 | 離房後畫面鎖盤、暫離與回復、順序和純文字 | 單一 HTTP 命令是否已先於排程保存 |
| 建立、加入與準備的 POST HTTP | B1 | 原憑證、兩席、重送、準備及 API 格式 | 未公開的全部收據內容與交易內部順序 |
| 落子 POST HTTP | B2 | 輪次、欄位、結果、重送及 HTTP 拒絕 | 僅從回應無法確定已提交或由誰裁定 |
| 同步與離開 POST HTTP | B3 | 原位續局、離席、期限、實際身分及結果 | 同步本身可能重評，無法用來首讀證明別的命令已保存 |
| 發送 POST 與讀取 GET messages | B4、D4 | 權限、原文字、重播與重啟後排序 | 目前沒有獨立聊天 store 宣告；GET 能取證，無法觸發 POST 效果 |
| OnlineRoomStore.registerRoom、joinRoom、ready、play、leave、sync、assessRooms | D1、D2、D3 | 以原席摘要執行資料交易，直接控制時間與先手 | HTTP 路由、Bearer 解析、回應結構與畫面 |
| OnlineRoomStore.members、moves、savedGame | D1、D2、D3 | 新連線首次唯讀取得現存席位、最後在線時間、有序棋步及最終裁定 | 無法觀察已離席者最後在線時間、完整收據或未公開欄位 |

公開方法為待開發能力，首次可用位置對應首個相關 TDD Slice。研究 §3–4 的公開方法宣告、SELECT 摘錄與環境建構證明可規劃獨立 store 邊界，已啟動 HTTP 的排程控制仍待驗。領域 `OnlineRoom.play/evaluate/checkIn/resign/finish` 可比對規則，缺少席位授權及 MySQL 提交。服務 `OnlineRoomService` 各命令可接受原 Authorization，宣告沒有足夠接線證據可取代獨立 store 或宣稱停用排程。

### 會改寫結果的入口與首次取證

| 情境與反例 | 候選及可重現性 | 選用、首讀與限制 |
| ---- | ---- | ---- |
| 落子回拒絕但偷偷寫一手，或兩個收據提交同一手。 | HTTP、service play、具原席摘要的 store play 都可送出；domain play 只覆蓋規則，addMove 跳過原角色及收據，sync/排程可另寫結果。 | BE-06 至 BE-11、BE-15 在任何同步前讀 moves/savedGame。DB-03 直接在獨立 store 驗提交，仍保留真 HTTP 回應。 |
| A 到期仍用原操作重播，收到原成功但漏掉另應保存的裁定。 | HTTP、service 及具相同收據識別的 store play 可重播；重啟、sync 和 assessRooms 都可能預先寫裁定。domain 不保存。 | DB-07 不啟動 HTTP；先讀 savedGame/members，若仍 in_progress 即 Red。BE-21、BE-22 保留原 HTTP 狀態、收據及快照。建房/加入/準備的公開 store 宣告未證實覆蓋到期評估交易，HTTP 歸因仍受排程限制。 |
| A 已到期還下新一手，拒絕後沒有保存 B 勝；B 仍在線且在自己回合提交新手。 | HTTP、service play、store play；assessRooms 或 sync 是其他可能寫入者；domain 無提交能力。 | DB-06 對 A 直接驗 store，首讀尚未裁定即失敗。BE-20 確認 HTTP 拒絕。BT-01 保留 B 角色合法行棋前提，在首讀核對沒有棋步增加及已逾時裁定，HTTP 仍可能由排程先寫。 |
| B 暫離但未到期，在 A 到期後未經同步直接行棋或發言，被誤認為已返。 | play、sendMessage 各是命令；sync/checkIn 會返；排程可評估，但不會確認 B 在線。 | BE-26 和 BE-40 先建立等待狀態，再於 t=31 送目標命令，首讀 members 若 B lastSeenAt=t31 即失敗。BE-25 是同前提真正同步的對照。 |
| A 到期時 B 暫離，B 直接離房，但結果錯判成 B 返房後獲勝。 | HTTP leave、service leave、store leave 保留原操作者；domain resign 只改記憶體；sync 可先造成 B 勝。 | DB-08 隔離 store，不先同步 B，直接首讀 resignation/A 勝。BE-27 驗原 HTTP 授權與離席。B 離房後 lastSeenAt 無公開唯讀觀測。 |
| 到期 A 新離房遭拒卻漏掉逾時裁定；仍在線的 B 離房可能覆蓋既成勝利。 | HTTP、service leave、store leave；sync、排程可能提前定局。 | DB-09 在無排程情況首讀裁定與有效席；BT-02 保留 A 的 HTTP 拒絕及不離席，BE-29 保留 B 正常離席但勝利不變。 |
| 延後評估以當下兩席都過期改判，而略過較早勝方。 | assessRooms(Clock)、sync、到期受影響命令能寫同結果；domain evaluate 只演算；savedGame 無業務寫入。 | DB-05 以獨立 store 首次評估及讀取逐組辨識；BE-23、BE-24、BE-25、FE-07 各保留原席回復、HTTP、操作時序與畫面。 |
| 逾期發訊拒絕或重播碰巧在排程已先裁定後才被觀察。 | 發訊 HTTP 是已知合法入口；GET messages 仅读，sync/assessRooms 可寫同一裁定，無獨立帶聊天授權及交易的 store 宣告。 | BE-39、BE-42、BE-43 先讀 savedGame/members 並核對 GET 原訊息；可以抓多訊息、續期和反常回應，無能力獨立歸因 HTTP 保存。 |
| PRE 已確認新盤，舊回應抵達後畫面短暫回到舊盤再被下一次同步修正。 | 狀態接收點、獨立頁可送回應；等待後再讀可能掩蓋。 | FE-02 在交付舊回應後、放行下次同步前觀察。控管接線待實作確認；FE-01 另驗完整雙頁。 |

## 測試資料與環境

### 環境

- **資料庫**：每例及分組各自初始化隔離 MySQL 8.4 schema 與 Flyway，清除房間、席位、棋局、棋步、時間、訊息和收據。重啟案例內維持同一資料庫。獨立 store 接測試容器連線且不啟動 HTTP。唯讀從與命令不同的連線取材。
- **時間與識別**：t=0 固定 UTC 2026-12-13T00:00:00Z；t 值是秒，29.999999 及 4.999999 保留微秒。時間案例只推進指定時鐘；另行控制頁面送出與隔離網路。A/B/C 為三個獨立高熵 Bearer 憑證，分屬小明／小華／小美。U1/U2/U3 為可由公開 store 呼叫方提供的三個不同 UUID，依序為 00000000-0000-4000-8000-000000000001、00000000-0000-4000-8000-000000000002、00000000-0000-4000-8000-000000000003。O 為一個由呼叫者生成的 UUID，同操作重播才沿用；其他操作識別相異。摘要按 D1 對應原憑證與每個實際請求。HTTP 產生的房碼、席位與棋局識別始終引用當次回應。
- **先手**：可控先手來源讓本文固定由第一席小明開局，紅方小明、黃方小華。單獨驗抽到第二席時以回應確知先手，兩席必須一致。
- **雙頁**：隔離後端 8194、前端 5194，Chromium 兩個獨立瀏覽器情境，重整沿用原情境；時間量測使用同一單調時間基準、兩個前景頁面連線且無額外延遲。HTTP/瀏覽器啟動與業務時鐘能力須按 research.md §4 確認。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 資料庫單席房 | 小明 U2，K7M4PX 等候房 U1 | t=0 透過 registerRoom 以小明、U1/U2、A 摘要及新操作識別註冊 | US1 DB-01 之後 |
| 資料庫空盤 | U1 小明先手，小華 U3 | 建「資料庫單席房」；小華以 joinRoom 加入；t=0 兩人各以 ready 準備，選第一席 | US1 DB-02 之後 |
| 資料庫首手盤 | 小明第 1 欄底格，輪到小華 | t=0 由「資料庫空盤」用小明 play 送第 1 手第 1 欄並保留操作識別及收據 | US1 DB-03 之後 |
| API 單席房 | 小明的等候房 | t=0 A 以新操作識別 POST /api/online/rooms 送小明，保留收據與 room.code | US1 BE-01 之後 |
| API 雙席房 | 小明與小華皆未準備 | 建「API 單席房」；B 以得到的 code 及暱稱小華 POST /api/online/rooms/join | US1 BE-02 之後 |
| API 空盤 | 兩席已開出一局，小明先手 | 建「API 雙席房」，兩席 t=0 各自以新操作識別 POST /api/online/rooms/{roomId}/ready | US1 BE-03 之後 |
| API 首手盤 | 小明在第 1 欄底格，輪到小華 | t=0 以「API 空盤」該局識別、A 及新操作識別 POST /api/online/rooms/{roomId}/moves，第 1 手第 1 欄，保留原收據及 body | US1 BE-06 之後 |
| API 滿第三欄 | 六顆棋同欄，輪到小明 | 建「API 空盤」後依次以兩席各自的原憑證和新操作識別 POST /api/online/rooms/{roomId}/moves，第 1 到 6 手皆第 3 欄 | US1 BE-06 之後 |
| API 直連四終局 | 七手後小明獲勝 | 建「API 空盤」後由雙席交替 POST /api/online/rooms/{roomId}/moves，欄 1、2、1、2、1、2、1 | US1 BE-12 之後 |
| 雙頁空盤 | 小明與小華在兩獨立情境 | 第一頁小明由「線上雙人」建房，第二頁小華用顯示房碼加入，兩頁各按「準備」 | US1 FE-01 之後 |
| API 一則訊息 | 首手盤及序號 1「你好」 | 「API 首手盤」t=0 以 A、新操作識別 POST /api/online/rooms/{roomId}/messages，messageText 為「你好」，保留回應的收據 | US3 BE-30 之後 |

第一手位於第 6 個 board 子陣列，欄 1 對應該陣列首格；收據 rowNumber=1。t=30 時，t=25 確認在線者恰到暫離門檻，t=26 確認者仍在線，t=20 確認者至 t=50 到期。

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

- 等於、為、維持、不變及相同使用逐值比較；房間與席位等由產生該識別的回應引用。JSON 物件欄位順序不影響收據相等。盤面、有序棋步、訊息與列依位置比較。
- 僅、只有、唯一、空與恰好均查完整集合及筆數；有效席清單以成員識別比較，無排序要求。無某文字或元素需檢查整個回應或指定可見清單。HTTP 代碼與 code 分別做精確比對。時間以微秒等值比較，≤ 使用單調經過時間包含等值。

### US1 與朋友從建房玩到終局

#### DB-01 註冊房間後可讀回席位

- **類型**：TDD Slice
- **介面／seam**：D1 `OnlineRoomStore.registerRoom/members`
- **意圖**：防止建房成功但無已提交席位
- **前置條件**：環境「資料庫、時間與識別」
- **輸入**：小明以 U1、房碼 K7M4PX、U2、憑證 A 摘要、新操作識別、建房請求摘要、t=0 呼叫 registerRoom
- **觀測通道**：Admission；以新連線 members(U1)
- **預期輸出**：Admission 回 U1/U2；席位清單僅小明 U2，未準備，lastSeenAt=t=0
- **必須不變**：無，房間為新建
- **預期 Red**：回 Admission 但新連線讀到零席
- **需求依據**：FR-001、FR-015

#### DB-02 開局後可讀回唯一空盤

- **類型**：TDD Slice
- **介面／seam**：D1/D2 `OnlineRoomStore.joinRoom/ready/savedGame`
- **意圖**：防止雙席準備卻未保存棋局
- **前置條件**：Fixture「資料庫單席房」；時間 t=0
- **輸入**：小華用 K7M4PX、U3、憑證 B 摘要、加入請求摘要及 t=0 加入；小明與小華各以不同操作識別及準備摘要呼叫 ready，時間 t=0、選擇第一席；小華重播準備
- **觀測通道**：ready 回傳；新連線 savedGame(U1)、members(U1)
- **預期輸出**：兩人已準備；savedGame 有一局，先手為 U2，棋步空，result=in_progress；重播指向同一局
- **必須不變**：雙席識別不變
- **預期 Red**：重播後回傳另一棋局識別
- **需求依據**：FR-003、FR-015、FR-016、US1-3

#### DB-03 確認棋步只寫一次

- **類型**：TDD Slice
- **介面／seam**：D2 `OnlineRoomStore.play/moves/savedGame`
- **意圖**：防止同手重送增加棋步
- **前置條件**：Fixture「資料庫空盤」
- **輸入**：以 A 摘要、相同新操作識別及落子摘要，同時以 t=0 對該局提交第 1 手第 7 欄兩次
- **觀測通道**：原回傳；新連線 moves(棋局識別)、savedGame(U1)
- **預期輸出**：兩次棋步收據一致；唯一棋步(1,7)，第 1 列落子，回傳換小華
- **必須不變**：棋局識別、先手與結果等於請求前
- **預期 Red**：兩筆棋步或重播再次換手
- **需求依據**：FR-005、FR-015、FR-016、SC-003

#### BE-01 建房收據可重播

- **類型**：TDD Slice
- **介面／seam**：B1 `POST /api/online/rooms`
- **意圖**：防止合法建房重送改發席位
- **前置條件**：環境「資料庫、時間與識別」
- **輸入**：A 兩次送相同 `{"operationId":O,"nickname":"小明"}`
- **觀測通道**：兩次 HTTP 回應；members(房間識別)
- **預期輸出**：皆 201，原收據相等；room.code 為回應產生的房碼，youMemberId 為原席；唯讀僅一席
- **必須不變**：第一次操作已確認的房間與席位識別
- **預期 Red**：第二次回收據含不同房間識別
- **需求依據**：FR-001、FR-015、FR-016、US1-1

#### BE-02 最後一席競爭

- **類型**：TDD Slice
- **介面／seam**：B1 `POST /api/online/rooms/join`
- **意圖**：防止房間超收第三席
- **前置條件**：Fixture「API 單席房」
- **輸入**：小華 B、小美 C 同時各送 `{"operationId":O,"code":原房碼,"nickname":本人暱稱}`；得席者重播同請求
- **觀測通道**：HTTP 回應；members(房間識別)
- **預期輸出**：競爭恰一個 201 與一個 409 ROOM_FULL；重播取得原 201 與收據；唯讀恰有創建者和成功者
- **必須不變**：小明原席
- **預期 Red**：兩請求皆 201 或持久席位多於二
- **需求依據**：FR-001、FR-002、FR-016、US1-1、US1-2

#### BE-03 準備重送只開一局

- **類型**：TDD Slice
- **介面／seam**：B1 `POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止同時準備使棋局被重建
- **前置條件**：Fixture「API 雙席房」
- **輸入**：小明與小華各送 `{"operationId":O}`，小華重送原操作
- **觀測通道**：HTTP 回應；members 與 savedGame 首讀
- **預期輸出**：先手小明，空盤 42 格 null 且 moveCount=0；重播原 200 與收據；兩席 ready=true 且只有原開局識別
- **必須不變**：房間與雙席識別
- **預期 Red**：重播後出現第二個棋局識別
- **需求依據**：FR-003、FR-016、US1-3

#### BE-04 同一操作識別不能改請求

- **類型**：TDD Slice
- **介面／seam**：B1 `POST /api/online/rooms`
- **意圖**：防止重用操作識別改寫請求
- **前置條件**：Fixture「API 單席房」
- **輸入**：A 保持原建房操作識別，暱稱改小美
- **觀測通道**：HTTP 回應；members(原房間識別)
- **預期輸出**：409，code=OPERATION_CONFLICT
- **必須不變**：原席暱稱小明
- **預期 Red**：201 且回新的房間
- **需求依據**：FR-016

#### BE-05 房外不能代為準備

- **類型**：TDD Slice
- **介面／seam**：B1 `POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止房外憑證操作席位
- **前置條件**：Fixture「API 雙席房」
- **輸入**：C 以新操作識別送準備
- **觀測通道**：HTTP 回應；members(原房間識別)
- **預期輸出**：403，code=ROOM_FORBIDDEN
- **必須不變**：兩席 ready=false
- **預期 Red**：200 或任一席變成 ready=true
- **需求依據**：FR-016

#### BE-06 同一 HTTP 落子重疊只確認一手

- **類型**：TDD Slice
- **介面／seam**：防止同一落子請求重疊產生額外一手
- **意圖**：防止同一落子請求重疊產生額外一手
- **前置條件**：Fixture「API 空盤」
- **輸入**：A 同時送兩次 `{"operationId":O,"gameId":本局識別,"turnNumber":1,"columnNumber":1}`
- **觀測通道**：HTTP 回應；首讀 moves、savedGame
- **預期輸出**：皆 200 且收據相等；棋子在第 1 欄底列；moveCount=1，下一手 2，currentMemberId=小華；唯讀只有 (1,1)
- **必須不變**：本局識別與先手
- **預期 Red**：手數 2、兩棋步或重播換手
- **需求依據**：FR-004、FR-005、FR-016、SC-003、US1-4

#### BE-07 不同識別競爭同一手

- **類型**：TDD Slice
- **介面／seam**：B2 `POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止同一手被兩個識別各自確認
- **前置條件**：Fixture「API 空盤」
- **輸入**：A 用兩個不同操作識別並行送第 1 手，欄分別為 1 和 7
- **觀測通道**：HTTP 回應；首讀 moves
- **預期輸出**：一筆落子成功、一筆拒絕，唯一棋步欄與成功收據相同
- **必須不變**：本局識別
- **預期 Red**：兩回應皆接受各自棋步
- **需求依據**：FR-005、FR-016、SC-003

#### BE-08 錯誤玩家落子

- **類型**：TDD Slice
- **介面／seam**：B2 `POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止錯誤玩家落子被確認
- **前置條件**：Fixture「API 空盤」
- **輸入**：小華 送該局 `operationId` 為新 UUID、`turnNumber`=1、`columnNumber`=1
- **觀測通道**：HTTP 回應；先用新連線讀 savedGame
- **預期輸出**：409 WRONG_TURN
- **必須不變**：唯讀 savedGame 的棋局識別、勝方、結果及有序棋步等於請求前
- **預期 Red**：200 且出現小華棋步
- **需求依據**：FR-005、US1-5

#### BE-09 過時手數落子

- **類型**：TDD Slice
- **介面／seam**：B2 `POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止過時手數落子被確認
- **前置條件**：Fixture「API 首手盤」；輪到小華
- **輸入**：小華 送該局 `operationId` 為新 UUID、`turnNumber`=1、`columnNumber`=2
- **觀測通道**：HTTP 回應；先用新連線讀 savedGame
- **預期輸出**：409 STALE_TURN
- **必須不變**：唯讀 savedGame 的棋局識別、勝方、結果及有序棋步等於請求前
- **預期 Red**：200 且多出一手
- **需求依據**：FR-005、US1-5

#### BE-10 滿欄落子

- **類型**：TDD Slice
- **介面／seam**：B2 `POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿欄落子被確認
- **前置條件**：Fixture「API 滿第三欄」
- **輸入**：小明 送該局 `operationId` 為新 UUID、`turnNumber`=7、`columnNumber`=3
- **觀測通道**：HTTP 回應；先用新連線讀 savedGame
- **預期輸出**：409 COLUMN_FULL
- **必須不變**：唯讀 savedGame 的棋局識別、勝方、結果及有序棋步等於請求前
- **預期 Red**：200 且持久棋步超過該欄六顆
- **需求依據**：FR-005、US1-5

#### BE-11 越界落子

- **類型**：TDD Slice
- **介面／seam**：B2 `POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止越界落子被確認
- **前置條件**：Fixture「API 空盤」
- **輸入**：小明 送該局 `operationId` 為新 UUID、`turnNumber`=1、`columnNumber`=0 和 8（各自重建）
- **觀測通道**：HTTP 回應；先用新連線讀 savedGame
- **預期輸出**：400 INVALID_COLUMN
- **必須不變**：唯讀 savedGame 的棋局識別、勝方、結果及有序棋步等於請求前
- **預期 Red**：200 且已保存該手
- **需求依據**：FR-005、US1-5

#### BE-12 各方向連四判勝

- **類型**：TDD Slice
- **介面／seam**：B2 `POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止合法連四未裁定
- **前置條件**：Fixture「API 空盤」
- **輸入**：各自重建並依序輪替，以新操作識別送欄序 1,2,1,2,1,2,1／1,1,2,2,3,3,4／1,2,2,3,4,3,3,4,5,4,4／7,6,6,5,4,5,5,4,3,4,4
- **觀測通道**：最後 HTTP 回應；savedGame
- **預期輸出**：各組最後一手 200，result=connect_four，winnerMemberId=小明；currentMemberId 與 turnNumber=null；savedGame 同結果與勝方
- **必須不變**：已確認的前綴棋步
- **預期 Red**：最後一手後仍 in_progress
- **需求依據**：FR-006、US1-6

#### BE-13 滿盤無連四判和

- **類型**：TDD Slice
- **介面／seam**：B2 `POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止無連四的滿盤仍開放下一手
- **前置條件**：Fixture「API 空盤」
- **輸入**：各手新操作識別，按次序在欄 3,5,2,1,7,7,2,1,7,4,7,2,6,7,4,2,5,6,1,3,2,7,2,4,5,6,5,4,4,6,1,5,5,3,4,1,6,1,6,3,3,3 落子
- **觀測通道**：最後回應與 savedGame
- **預期輸出**：第 42 手 200，moveCount=42，無空格，result=draw，winnerMemberId=null；手數與當前玩家的下一手欄位皆 null；唯讀結果一致
- **必須不變**：前 41 筆棋步相同
- **預期 Red**：仍為 in_progress
- **需求依據**：FR-006、US1-6

#### BE-14 滿盤最後一手連四判勝

- **類型**：TDD Slice
- **介面／seam**：B2 `POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿盤掩蓋末手連四
- **前置條件**：Fixture「API 空盤」
- **輸入**：各手新操作識別，按次序在欄 5,4,1,3,1,4,2,4,3,3,5,3,7,1,6,1,2,6,1,6,3,7,2,2,6,6,5,2,4,3,7,2,7,6,4,4,1,7,7,5,5,5 落子
- **觀測通道**：最後回應與 savedGame
- **預期輸出**：第 42 手 200，moveCount=42，無空格，result=connect_four，winnerMemberId=小華；手數與當前玩家的下一手欄位皆 null；唯讀結果一致
- **必須不變**：前 41 筆棋步相同
- **預期 Red**：回傳 draw
- **需求依據**：FR-006、US1-6

#### BE-15 終局後落子

- **類型**：TDD Slice
- **介面／seam**：B2 `POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止終局後落子被確認
- **前置條件**：Fixture「API 直連四終局」
- **輸入**：小華 送該局 `operationId` 為新 UUID、`turnNumber`=8、`columnNumber`=2
- **觀測通道**：HTTP 回應；先用新連線讀 savedGame
- **預期輸出**：409 GAME_FINISHED
- **必須不變**：唯讀 savedGame 的棋局識別、勝方、結果及有序棋步等於請求前
- **預期 Red**：200 且存入第 8 手
- **需求依據**：FR-005、US1-5

#### BE-16 等候房離席清除準備

- **類型**：TDD Slice
- **介面／seam**：B3 `POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止新人補位沿用原玩家的準備
- **前置條件**：Fixture「API 雙席房」；小明先送準備，小華維持未準備
- **輸入**：小華以新操作識別離房；新連線首讀 members；小美再用原碼加入
- **觀測通道**：離房與加入 HTTP 回應；補位前唯讀
- **預期輸出**：離房 200 且 room=null；首讀僅小明，ready=false；小美加入 201 並取得空席，兩席未準備
- **必須不變**：小明原房與席位
- **預期 Red**：首讀小明仍 ready=true
- **需求依據**：FR-007、US1-7

#### BE-17 最後離房使舊碼失效

- **類型**：TDD Slice
- **介面／seam**：B3 `POST /api/online/rooms/{roomId}/leave`、B1 `POST /api/online/rooms/join`
- **意圖**：防止關閉後沿用舊房碼
- **前置條件**：Fixture「API 單席房」
- **輸入**：小明離房後按原識別重播；另以小華和原房碼送加入
- **觀測通道**：HTTP 回應與 members
- **預期輸出**：兩次離房皆 200、同收據及 room=null，唯讀零席；加入 404 ROOM_NOT_FOUND
- **必須不變**：原離房收據相同
- **預期 Red**：舊碼加入回 201
- **需求依據**：FR-002、FR-007、FR-016、US1-2、US1-7

#### FE-01 雙頁開局至七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1/F2、B1/B2/B3 雙頁流程
- **意圖**：防止獨立頁面無法共享一局完整棋局
- **前置條件**：環境「雙頁、時間與識別」
- **輸入**：
  1. 小明在第一頁選「線上雙人」，用暱稱小明按「建立房間」，小華在另一頁以顯示房碼與暱稱小華按「加入房間」。
  2. 兩頁各點「準備」。
  3. 小明第 1 欄、小華第 2 欄交替至七手。
- **觀測通道**：兩頁的房碼、雙席、盤面、手數、按鈕與結果；第 1 手成功回應與對手畫面共用單調時間基準
- **預期輸出**：
  1. 同一房碼，兩頁各為自己的原席。
  2. 雙方顯示同一空盤，小明見「輪到你了」，小華見「等待對手落子」。
  3. 兩頁每手棋步、手數與回合一致，第 1 手從成功回應到小華顯示該手與新回合 ≤2 秒；第 7 手後皆顯示「小明獲勝」，小明第 1 欄底四格為紅棋，所有落子欄鎖定。
- **必須不變**：同一房間與原席身份在整段流程相同
- **預期 Red**：對手停在前一盤或第 7 手兩頁勝方不同
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 較舊快照不能倒退畫面

- **類型**：TDD Slice
- **介面／seam**：F2 棋盤與同步狀態更新
- **意圖**：防止晚到舊房間狀態覆蓋較新棋盤
- **前置條件**：Fixture「雙頁空盤」
- **輸入**：保留同房空盤回應，讓小明第 1 欄落子回應先抵達，再交付舊空盤回應
- **觀測通道**：小明頁面盤格、手數與控件；交付舊回應後且放行任何再次同步前
- **預期輸出**：仍顯示 1 手與「等待對手落子」，落子欄仍停用
- **必須不變**：較新盤面的第 1 欄底格顏色及手數
- **預期 Red**：舊回應令盤面空白且回到 0 手
- **需求依據**：FR-004、US1-4

#### FE-03 同機雙人可以繼續輪流對戰

- **類型**：TDD Slice
- **介面／seam**：F1 模式選單與同機棋盤
- **意圖**：防止線上入口破壞同機模式
- **前置條件**：環境「雙頁」
- **輸入**：選「同機雙人」，依序落第 1、2 欄再回模式選單
- **觀測通道**：同機棋盤與選單
- **預期輸出**：第 1、2 欄底列分別有紅黃棋；可返回至模式選單
- **必須不變**：無，從空選單開始
- **預期 Red**：第二手未換色或無法操作
- **需求依據**：FR-017、US1-8

#### FE-04 人機可回應玩家走棋

- **類型**：TDD Slice
- **介面／seam**：F1 模式選單與人機棋盤
- **意圖**：防止線上入口破壞人機模式
- **前置條件**：環境「雙頁」
- **輸入**：選「人機對戰」，玩家落第 4 欄
- **觀測通道**：玩家席、電腦席、棋盤及控制
- **預期輸出**：電腦走棋期間停用輸入，回應後兩方各有一顆棋
- **必須不變**：玩家首顆棋留在第 4 欄底列
- **預期 Red**：電腦未增加棋子或電腦回合仍可輸入
- **需求依據**：FR-017、US1-8

#### FE-05 線上桌遊配色與字體

- **類型**：TDD Slice
- **介面／seam**：防止線上棋盤的呈現偏離指定樣式
- **意圖**：防止線上房使用錯誤棋色
- **前置條件**：Fixture「雙頁空盤」
- **輸入**：雙方分別走第 1、2 欄
- **觀測通道**：頁面顯示棋子及其樣式、背景與字體
- **預期輸出**：背景 #0B1630；紅棋 #F76472、黃棋 #FFD15C；字體為 system-ui, -apple-system, BlinkMacSystemFont, sans-serif
- **必須不變**：房間背景與字體在走棋後仍依原配置
- **預期 Red**：兩顆棋顏色相同、背景不同於 #0B1630，或字體清單不相符
- **需求依據**：FR-018、US1-8

#### FE-06 滿房與失效房碼提示

- **類型**：TDD Slice
- **介面／seam**：F1 入房表單
- **意圖**：防止加入遭拒時缺少對應原因
- **前置條件**：Fixture「API 雙席房」；另各自建立 API 單席房並讓末席離開
- **輸入**：小美在各獨立頁填該房碼與小美，按「加入房間」
- **觀測通道**：入房區錯誤與頁面座位
- **預期輸出**：滿房提示「房間已滿」；已關房提示「找不到房間，或房碼已失效」；不能進房
- **必須不變**：小美仍在入房表單
- **預期 Red**：滿房或舊碼誤顯示入房成功
- **需求依據**：FR-002、US1-2

### US2 離線後在期限內續局

#### DB-04 原席同步跨暫離界線

- **類型**：TDD Slice
- **介面／seam**：D3 `OnlineRoomStore.sync/members`
- **意圖**：防止以同步後的時間判斷原席期限
- **前置條件**：Fixture「資料庫首手盤」；B 在 t=29 同步；每組獨立
- **輸入**：A 以原 tokenHash 在 t=29.999999、t=30 各自呼叫 sync
- **觀測通道**：sync 回傳；目標回傳（如有）；結束後立即以新連線唯讀 savedGame 及 members，任何同步前
- **預期輸出**：前者 playing 且 A 的 lastSeenAt=29.999999；後者存 timeout，勝方 B 且 A 的 lastSeenAt=0
- **必須不變**：已確認棋步 (1,1)、先手與棋局識別相同
- **預期 Red**：到期組因 lastSeenAt 被寫成 30 仍可行棋
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-3、US2-4

#### DB-05 離線延後評估保留生效時結果

- **類型**：TDD Slice
- **介面／seam**：D2/D3 `OnlineRoomStore.assessRooms/savedGame`
- **意圖**：防止延後評估把既成逾時勝利改成作廢
- **前置條件**：Fixture「資料庫首手盤」；A t=0，B 分別在 t=25 或 t=26 完成 sync；關閉其他寫入者
- **輸入**：各組首次 assessRooms(Clock=t60)，再以 t=61 評估
- **觀測通道**：每次返回後立即以 savedGame 與 members 首讀
- **預期輸出**：B 在 t=25 組作廢且勝方 null，在 t=26 組 timeout 且勝方 B；再評估結果相同
- **必須不變**：已確認棋步仍為 (1,1)，兩席在線時間不變
- **預期 Red**：t=26 組被依 t=60 當下雙到期改判 void
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-06 過期先手的新落子拒絕也保存對手勝

- **類型**：TDD Slice
- **介面／seam**：D2/D3 `OnlineRoomStore.play/savedGame/members`
- **意圖**：防止拒絕分支未完成應有的裁定
- **前置條件**：Fixture「資料庫空盤」；A t=0、B t=29 同步，沒有 HTTP 或排程
- **輸入**：A 以原摘要、新操作識別與落子摘要、該局第 1 手第 7 欄，now=t30 呼叫 play
- **觀測通道**：目標回傳（如有）；結束後立即以新連線唯讀 savedGame 及 members，任何同步前
- **預期輸出**：落子拒絕；首讀 result=timeout、winner=B
- **必須不變**：空盤、原席在線時間 A t0 與 B t29
- **預期 Red**：回拒絕但首讀 in_progress
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### DB-07 原操作重播不能跳過到期裁定

- **類型**：TDD Slice
- **介面／seam**：D2/D3 `OnlineRoomStore.play/savedGame/members`
- **意圖**：防止落子重播在裁定保存前直接返回
- **前置條件**：Fixture「資料庫首手盤」；B t=29 已同步，沒有 HTTP 或排程
- **輸入**：A 於 t=30 用第 1 手完全相同的原 operationId、摘要、棋局、手數與欄重播
- **觀測通道**：目標回傳（如有）；結束後立即以新連線唯讀 savedGame 及 members，任何同步前
- **預期輸出**：回原棋步收據，首讀 timeout 且勝方 B
- **必須不變**：已確認棋步 (1,1)、先手與棋局識別相同；在線時間 A t0、B t29
- **預期 Red**：原收據吻合但唯讀首查 in_progress
- **需求依據**：FR-010、FR-016、US2-4

#### DB-08 未到期的暫離席直接認輸

- **類型**：TDD Slice
- **介面／seam**：D2/D3 `OnlineRoomStore.leave/savedGame/members`
- **意圖**：防止離房被誤作同步回席
- **前置條件**：Fixture「資料庫首手盤」；B 完成 t=20 同步，沒有 HTTP 或排程
- **輸入**：B 在 t=31 以原摘要、新操作識別與離房摘要呼叫 leave
- **觀測通道**：目標回傳（如有）；結束後立即以新連線唯讀 savedGame 及 members，任何同步前
- **預期輸出**：原命令確認離房；首讀 result=resignation、winner=A；B 不在有效席清單
- **必須不變**：已確認棋步 (1,1)、先手與棋局識別相同；A 最後在線 t0
- **預期 Red**：勝方變成 B（timeout）或結果仍 in_progress
- **需求依據**：FR-008、FR-010、FR-016、US2-1、US2-4

#### DB-09 已到期席離房被拒仍保存逾時裁定

- **類型**：TDD Slice
- **介面／seam**：防止被拒的逾期離房漏掉已生效的逾時裁定
- **意圖**：防止過期離房把逾時結果寫成認輸
- **前置條件**：Fixture「資料庫首手盤」；B t=29 已同步，沒有 HTTP 或排程
- **輸入**：A 用原摘要、新操作識別與離房摘要在 t=30 呼叫 leave
- **觀測通道**：目標回傳（如有）；結束後立即以新連線唯讀 savedGame 及 members，任何同步前
- **預期輸出**：離房遭拒；首讀 result=timeout、winner=B；A 仍在 seats 且 lastSeenAt=t0
- **必須不變**：已確認棋步 (1,1)、先手與棋局識別相同
- **預期 Red**：唯讀看到 resignation 或 A 席消失
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE-18 原對局辨識五秒暫離

- **類型**：TDD Slice
- **介面／seam**：防止暫離門檻在錯誤時點生效
- **意圖**：防止低於五秒先暫停或滿五秒仍未暫停
- **前置條件**：Fixture「API 首手盤」；兩組從 t=0 各自重建，無其他客戶端同步
- **輸入**：B 分別在 t=4.999999 與 t=5 送空 body 同步
- **觀測通道**：B 的 HTTP 快照
- **預期輸出**：分別 200 playing、A online，以及 200 paused、A away
- **必須不變**：已確認棋步 (1,1)、先手與棋局識別相同
- **預期 Red**：t=5 仍 playing
- **需求依據**：FR-009、US2-2

#### BE-19 暫停時拒絕在線對手落子

- **類型**：TDD Slice
- **介面／seam**：B2 `POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止暫停時接受在線者的落子
- **前置條件**：Fixture「API 首手盤」；B 於 t=5 同步看見 paused，輪到 B
- **輸入**：B 於 t=6 送新操作識別、該局、第 2 手第 2 欄
- **觀測通道**：HTTP 回應；首讀 savedGame、members
- **預期輸出**：409 GAME_PAUSED；B lastSeenAt=t5
- **必須不變**：已確認棋步 (1,1)、先手與棋局識別相同；B 的最後在線時間仍為 t5
- **預期 Red**：200 且增加第 2 手
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-20 到期者的空盤新請求只拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2 `POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止合法時可下的落子在到期後仍成功
- **前置條件**：Fixture「API 空盤」；A t=0，B t=29 同步
- **輸入**：A 以新操作識別於 t=30 送該局第 1 手第 7 欄
- **觀測通道**：HTTP 回應；首讀 savedGame、members
- **預期輸出**：403 RECONNECT_EXPIRED，持久結果 timeout、勝方 B
- **必須不變**：棋步空、A 最後在線 t0
- **預期 Red**：200 存入棋步或首次唯讀仍 in_progress
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-21 到期者重播原落子只讀當前裁定

- **類型**：TDD Slice
- **介面／seam**：B2 `POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止到期重播被當成新操作
- **前置條件**：Fixture「API 首手盤」；B t=29 同步
- **輸入**：A t=30 使用原憑證及原第 1 手 body 重播
- **觀測通道**：原 HTTP 回應及首讀 savedGame、members
- **預期輸出**：200；原收據完全相等；room.status=finished、canAct=false、messages=[]，持久結果 timeout 且勝方 B
- **必須不變**：已確認棋步 (1,1)、先手與棋局識別相同；A lastSeenAt=t0
- **預期 Red**：403 拒絕重播，或 200 但 room 回舊 playing
- **需求依據**：FR-010、FR-016、US2-4

#### BE-22 到期者重播准入與準備收據

- **類型**：TDD Slice
- **介面／seam**：B1 建房、加入及準備 POST
- **意圖**：防止到期時沒收本人已確認的收據
- **前置條件**：Fixture「API 首手盤」；各組獨立；測建立者 A 時 B t=29 同步，測加入者 B 時 A t=29 同步
- **輸入**：到期原操作者在 t=30 各以自己的原憑證、操作識別和原 body 重播建房、加入或準備
- **觀測通道**：原及重播 HTTP 回應；首讀 savedGame、members
- **預期輸出**：建房／加入原 201、準備原 200；收據與原成功收據相等；room 指當前已結束狀態、canAct=false、messages=[]；未逾期的對手為已保存勝方
- **必須不變**：已確認棋步 (1,1)、先手與棋局識別相同；請求者 lastSeenAt=t0
- **預期 Red**：過期重播回 403 或回原開局快照
- **需求依據**：FR-010、FR-016、US2-4

#### BE-23 原身分重啟後期限內回來

- **類型**：TDD Slice
- **介面／seam**：B3 `POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止服務重啟遺失原席的最後確認盤面
- **前置條件**：Fixture「API 首手盤」；停止 HTTP，保留原 MySQL 與同一業務時鐘
- **輸入**：t=26 重啟 HTTP，B 於 t=26 先送同步；A 於 t=29.999999 以原憑證同步；小美另以原房碼嘗試加入
- **觀測通道**：雙方 HTTP 回應；savedGame 與 members
- **預期輸出**：原房原席及原棋局、moveCount=1、輪到 B；A 返回後 playing；小美無法獲配原席
- **必須不變**：已確認棋步 (1,1)、先手與棋局識別相同
- **預期 Red**：A 回來獲新席或首手消失
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-24 兩席相繼到期維持等待至作廢

- **類型**：TDD Slice
- **介面／seam**：B3 `POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止第一席到期時提前判定雙方作廢
- **前置條件**：Fixture「API 首手盤」；B t=20 用原身分同步，此後無 B 同步
- **輸入**：A 於 t=30、t=49.999999、t=50、t=51 依次送同步
- **觀測通道**：HTTP 快照；每步先唯讀 savedGame、members 再進下一步
- **預期輸出**：前兩次 200 paused、canAct=false；後兩次 200 finished、result=void、winnerMemberId=null；首讀 at t50 即保存 void
- **必須不變**：已確認棋步 (1,1)、先手與棋局識別相同；A/B lastSeenAt 為 t0/t20
- **預期 Red**：t30 已作廢，或 t50 仍等待
- **需求依據**：FR-009、FR-010、FR-016、US2-4

#### BE-25 較晚到期的暫離席同步返回獲勝

- **類型**：TDD Slice
- **介面／seam**：B3 `POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止另一席已到期後仍恢復可行棋
- **前置條件**：Fixture「API 首手盤」；B t=20 同步；A t=30 同步只見等待
- **輸入**：B t=31 用原憑證送空 body 同步
- **觀測通道**：HTTP 回應；首讀 savedGame、members
- **預期輸出**：200 finished、timeout、winnerMemberId=B；同結果已保存；B lastSeenAt=t31
- **必須不變**：已確認棋步 (1,1)、先手與棋局識別相同；A 仍 t0
- **預期 Red**：返回後 playing 或 void
- **需求依據**：FR-010、FR-011、US2-4

#### BE-26 較晚到期的暫離席落子不能返回

- **類型**：TDD Slice
- **介面／seam**：B2 `POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止暫離玩家以落子取回在線狀態
- **前置條件**：Fixture「API 首手盤」；B t=20 同步；A t=30 同步只見等待
- **輸入**：B t=31 送新操作識別、第 2 手、第 2 欄
- **觀測通道**：HTTP 回應；首讀 savedGame、members
- **預期輸出**：409 GAME_PAUSED；savedGame=in_progress；B lastSeenAt=t20
- **必須不變**：已確認棋步 (1,1)、先手與棋局識別相同；A lastSeenAt=t0
- **預期 Red**：timeout 被誤提前判給 B
- **需求依據**：FR-009、FR-010、US2-2、US2-4

#### BE-27 較晚到期的暫離席離房判認輸

- **類型**：TDD Slice
- **介面／seam**：B3 `POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止把暫離者主動離房當成重連勝利
- **前置條件**：Fixture「API 首手盤」；B t=20 同步；A t=30 同步只見等待
- **輸入**：B t=31 原憑證送新離房操作識別
- **觀測通道**：HTTP 回應；首讀 savedGame、members
- **預期輸出**：200、room=null；result=resignation 且 winner=A；B 有效席移除
- **必須不變**：已確認棋步 (1,1)、先手與棋局識別相同；A lastSeenAt=t0
- **預期 Red**：保存 timeout 且勝方 B
- **需求依據**：FR-008、FR-010、US2-1、US2-4

#### BE-28 未到期在線席離房判認輸

- **類型**：TDD Slice
- **介面／seam**：B3 `POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止正常對局離房沒有裁定
- **前置條件**：Fixture「API 首手盤」
- **輸入**：A 在 t=1 送新離房操作識別
- **觀測通道**：HTTP 回應；首讀 savedGame、members
- **預期輸出**：200、room=null；result=resignation、winner=B；有效席僅 B
- **必須不變**：已確認棋步 (1,1)、先手與棋局識別相同
- **預期 Red**：首查仍 in_progress
- **需求依據**：FR-008、FR-015、US2-1

#### BE-29 較晚到期的在線席離房保留生效的勝利

- **類型**：TDD Slice
- **介面／seam**：B3 `POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止先發生的逾時勝利被後來離房覆蓋
- **前置條件**：Fixture「API 首手盤」；B t=29 同步
- **輸入**：B t=30 用新操作識別離房
- **觀測通道**：HTTP 回應；首讀 savedGame、members
- **預期輸出**：200、room=null；result=timeout、winner=B；B 離席
- **必須不變**：已確認棋步 (1,1)、先手與棋局識別相同；A lastSeenAt=t0
- **預期 Red**：勝方成為 A
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BT-01 在線對手到期點落子

- **類型**：TDD Slice
- **介面／seam**：B2 `POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止已生效的逾時勝利仍容許新增棋步
- **前置條件**：Fixture「API 首手盤」；B 在 t=29 同步且輪到 B；沒有其他用戶同步
- **輸入**：B t=30 以新操作識別送該局、第 2 手第 2 欄
- **觀測通道**：HTTP 回應；立即用獨立連線讀 savedGame 和 members，期間不送同步
- **預期輸出**：拒絕該手，首讀 savedGame 為 timeout 且 winner=B，唯讀只有 (1,1)
- **必須不變**：棋局識別不變，A/B 在線時間 t0/t29
- **預期 Red**：接受第 2 手或首讀尚未保存 B 勝
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BT-02 到期原席新離房保留逾時裁定

- **類型**：TDD Slice
- **介面／seam**：防止到期原席的新離房被當作有權限的認輸
- **意圖**：防止到期原席主動離房改判認輸
- **前置條件**：Fixture「API 首手盤」；B t=29 同步；A t=0
- **輸入**：A t=30 以原憑證送新離房操作識別
- **觀測通道**：HTTP 回應；立即用獨立連線讀 savedGame 和 members，期間不送同步
- **預期輸出**：403 RECONNECT_EXPIRED；首讀為 timeout 且 winner=B，A 原席仍有效佔位
- **必須不變**：原棋步及 A lastSeenAt=t0
- **預期 Red**：拒絕後結果仍未裁定，或 A 席消失
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### FE-07 兩頁斷線返回與逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3、B3 雙頁續局
- **意圖**：防止原頁失去已確認棋局
- **前置條件**：Fixture「雙頁空盤」；每支從相同空盤獨立建立，控制頁面網路和業務時鐘
- **輸入**：
  1. 小明下第 1 欄後隔離小明的連線，t=5 讓小華同步。
  2. 恢復分支中小華 t=25 同步；小明 t=29 原頁重整並恢復同步。
  3. 逾時分支中小華 t=29 同步；至 t=30 仍隔離小明，讓小華同步。
- **觀測通道**：雙頁已確認棋盤、回合、狀態列、原座與欄按鈕
- **預期輸出**：
  1. 小華見「等待重連」，第 1 欄底有原棋且停用落子。
  2. 小明依原房原座回到已確認 1 手，輪到小華，對局繼續。
  3. 小華看到自己的逾時勝利，棋盤鎖定且仍為 1 手。
- **必須不變**：已確認第 1 手及房間識別不變
- **預期 Red**：重整後占用新席，或逾時後棋盤仍可落子
- **需求依據**：FR-004、FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4

#### FE-08 主動離房後對手棋盤鎖定

- **類型**：TDD Slice
- **介面／seam**：F3 離房流程
- **意圖**：防止認輸後對手仍可落子
- **前置條件**：Fixture「雙頁空盤」
- **輸入**：小明按「離開房間」，確認「離開將判為認輸」
- **觀測通道**：小華頁面結果及欄按鈕
- **預期輸出**：顯示「小華獲勝。小明已認輸」且欄全停用
- **必須不變**：棋盤仍空
- **預期 Red**：對手看到可落子棋盤
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

#### BE-30 訊息依確認順序持久保存

- **類型**：TDD Slice
- **介面／seam**：B4/D4 `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止重啟改變房內訊息順序
- **前置條件**：Fixture「API 首手盤」
- **輸入**：A 與 B 在 t=1 依序以新操作識別送「你好」「收到」，停止再啟動 HTTP，沿用同一 MySQL；t=2 從兩席讀清單
- **觀測通道**：HTTP；回應後由仍具資格席位以 `GET /api/online/rooms/{roomId}/messages` 首讀列表，並唯讀 savedGame 及 members
- **預期輸出**：兩次發送均 200；兩席按序收到序號 1、2，原暱稱、senderMemberId 與原文字
- **必須不變**：原棋局、唯一棋步、A 與 B lastSeenAt=t0
- **預期 Red**：重啟後清單為空或順序顛倒
- **需求依據**：FR-012、FR-015、SC-004、SC-005、US3-1

#### BE-31 聊天允許未到期的等候及終局席

- **類型**：TDD Slice
- **介面／seam**：B4 `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止仍有權限的非行棋階段無法使用聊天
- **前置條件**：Fixture「API 雙席房」與「API 直連四終局」各自獨立
- **輸入**：A 以原憑證、各用新操作識別送 `messageText` 為「你好」；B 讀列表
- **觀測通道**：HTTP 回應與 B 唯讀列表
- **預期輸出**：200 且依序讀到小明的唯一訊息「你好」
- **必須不變**：終局組原勝方與 7 手棋盤保留；等候房仍未開局
- **預期 Red**：終局的仍有資格 B 看不到訊息
- **需求依據**：FR-012、FR-015、SC-005

#### BE-32 聊天有效長度含上限

- **類型**：TDD Slice
- **介面／seam**：B4 `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止把 Unicode 碼位上限誤算成 UTF-16 長度
- **前置條件**：Fixture「API 首手盤」
- **輸入**：各自重建，A 分別送 1、99、100 個「🙂」，各次使用新操作識別
- **觀測通道**：HTTP；回應後由仍具資格席位以 `GET /api/online/rooms/{roomId}/messages` 首讀列表，並唯讀 savedGame 及 members
- **預期輸出**：皆 200，列表唯一訊息的 messageText 等於送出的原字串
- **必須不變**：原棋局與 savedGame 的唯一棋步 (1,1)、先手、結果不變
- **預期 Red**：100 個「🙂」被拒成超過上限
- **需求依據**：FR-012、FR-013

#### BE-33 拒絕純空白訊息

- **類型**：TDD Slice
- **介面／seam**：B4 `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止接受純空白訊息
- **前置條件**：Fixture「API 一則訊息」
- **輸入**：小華 送新操作識別與 messageText 為兩個空格
- **觀測通道**：HTTP；回應後由仍具資格席位以 `GET /api/online/rooms/{roomId}/messages` 首讀列表，並唯讀 savedGame 及 members
- **預期輸出**：400 MESSAGE_BLANK
- **必須不變**：原棋局與 savedGame 的唯一棋步 (1,1)、先手、結果不變；原清單只有小明序號 1 的「你好」
- **預期 Red**：200 且清單有第 2 筆
- **需求依據**：FR-013、US3-2

#### BE-34 拒絕超長訊息

- **類型**：TDD Slice
- **介面／seam**：B4 `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止接受超長訊息
- **前置條件**：Fixture「API 一則訊息」
- **輸入**：小華 送新操作識別與 messageText 為 101 個「🙂」
- **觀測通道**：HTTP；回應後由仍具資格席位以 `GET /api/online/rooms/{roomId}/messages` 首讀列表，並唯讀 savedGame 及 members
- **預期輸出**：400 MESSAGE_TOO_LONG
- **必須不變**：原棋局與 savedGame 的唯一棋步 (1,1)、先手、結果不變；原清單只有小明序號 1 的「你好」
- **預期 Red**：200 且清單有第 2 筆
- **需求依據**：FR-013、US3-2

#### BE-35 拒絕房外訪客寫入訊息

- **類型**：TDD Slice
- **介面／seam**：B4 `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外訪客寫入訊息
- **前置條件**：Fixture「API 一則訊息」
- **輸入**：小美 C 送新操作識別與 messageText 為「路過」
- **觀測通道**：HTTP；回應後由仍具資格席位以 `GET /api/online/rooms/{roomId}/messages` 首讀列表，並唯讀 savedGame 及 members
- **預期輸出**：403 ROOM_FORBIDDEN
- **必須不變**：原棋局與 savedGame 的唯一棋步 (1,1)、先手、結果不變；原清單只有小明序號 1 的「你好」
- **預期 Red**：200 且小美取得房內訊息，或清單增加一筆
- **需求依據**：FR-013、US3-2

#### BE-36 房外讀取不得揭露訊息

- **類型**：TDD Slice
- **介面／seam**：B4 `GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止有房碼的房外訪客讀到聊天
- **前置條件**：Fixture「API 一則訊息」
- **輸入**：小美用房外憑證 C 查列表
- **觀測通道**：HTTP；小華另以原席讀取
- **預期輸出**：小美 403 ROOM_FORBIDDEN 且回應零則房內訊息；小華讀到唯一原訊息
- **必須不變**：原棋局與 savedGame 的唯一棋步 (1,1)、先手、結果不變
- **預期 Red**：小美讀到「你好」
- **需求依據**：FR-013、SC-005、US3-2

#### BE-37 同一訊息重送只產生一筆

- **類型**：TDD Slice
- **介面／seam**：B4 `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止聊天重送重複入列
- **前置條件**：Fixture「API 一則訊息」
- **輸入**：B 在 t=2 並行送兩個完全相同的 `{"operationId":O,"messageText":"收到"}`，再用原識別重取一次
- **觀測通道**：HTTP；回應後由仍具資格席位以 `GET /api/online/rooms/{roomId}/messages` 首讀列表，並唯讀 savedGame 及 members
- **預期輸出**：皆 200 且收據完全相同；清單為序號 1「你好」、2「收到」，小華為第二筆發訊者
- **必須不變**：原棋局與 savedGame 的唯一棋步 (1,1)、先手、結果不變；B lastSeenAt=t0
- **預期 Red**：兩則「收到」分占序號 2、3
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-38 不同訊息競爭不共用序號

- **類型**：TDD Slice
- **介面／seam**：B4 `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止不同命令同時取得相同訊息序號
- **前置條件**：Fixture「API 一則訊息」
- **輸入**：A 送「再一手」、B 送「好的」，不同操作識別同時提交
- **觀測通道**：HTTP；回應後由仍具資格席位以 `GET /api/online/rooms/{roomId}/messages` 首讀列表，並唯讀 savedGame 及 members
- **預期輸出**：皆 200，序號分別占 2 與 3；列表按照序號升序，內容與各自收據相同
- **必須不變**：原棋局與 savedGame 的唯一棋步 (1,1)、先手、結果不變；序號 1 原訊息不變
- **預期 Red**：兩收據有相同序號或僅保存一筆
- **需求依據**：FR-012、FR-015、FR-016

#### BE-39 到期者新發言拒絕並保留應有裁定

- **類型**：TDD Slice
- **介面／seam**：B4 `POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期者新增訊息
- **前置條件**：Fixture「API 一則訊息」；A t=0、B t=29 已同步
- **輸入**：A 在 t=30 用新操作識別送「遲到」
- **觀測通道**：HTTP；回應後由仍具資格席位以 `GET /api/online/rooms/{roomId}/messages` 首讀列表，並唯讀 savedGame 及 members
- **預期輸出**：403 RECONNECT_EXPIRED；持久結果 timeout、B 勝；B 讀到僅原訊息
- **必須不變**：已確認棋步相同；A lastSeenAt=t0
- **預期 Red**：新增「遲到」、A 時間續期或首讀仍在進行
- **需求依據**：FR-010、FR-013、FR-016

#### BE-40 暫離未到期者發言不構成返回

- **類型**：TDD Slice
- **介面／seam**：B4 `POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止合資格暫離席發言時被誤判成返回
- **前置條件**：Fixture「API 一則訊息」；B 在 t=20 同步；A t=30 同步看到 paused
- **輸入**：B t=31 用新操作識別送「等一下」
- **觀測通道**：HTTP；回應後由仍具資格席位以 `GET /api/online/rooms/{roomId}/messages` 首讀列表，並唯讀 savedGame 及 members
- **預期輸出**：200，列表序號 2 為「等一下」，room.status=paused，保存棋局仍 in_progress
- **必須不變**：B lastSeenAt=t20、A t0；原棋局與 savedGame 的唯一棋步 (1,1)、先手、結果不變
- **預期 Red**：發言使 B 勝或 lastSeenAt 變成 t31
- **需求依據**：FR-009、FR-010、FR-012

#### BE-41 到期憑證拒絕讀取列表且同步無訊息

- **類型**：TDD Slice
- **介面／seam**：B4 `GET /api/online/rooms/{roomId}/messages`、B3 `POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止到期席從列表或同步取得聊天
- **前置條件**：Fixture「API 一則訊息」；B 在 t=20 同步
- **輸入**：A 在 t=30 先讀列表，隨後送同步；B 在 t=31 同步成為逾時勝方，再由 A 讀列表及同步
- **觀測通道**：四次 A 的 HTTP 回應；B 的同步及 savedGame、members
- **預期輸出**：A 兩次列表都是 403 ROOM_FORBIDDEN；兩次同步皆 200、canAct=false、messages=[]，先 paused 後 finished；B 仍可讀原訊息
- **必須不變**：A lastSeenAt=t0；原棋步相同
- **預期 Red**：到期同步含「你好」或列表回 200
- **需求依據**：FR-010、FR-013、SC-005

#### BE-42 到期發訊重播保留本人收據

- **類型**：TDD Slice
- **介面／seam**：B4 `POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止重播舊發訊洩漏整房訊息
- **前置條件**：Fixture「API 一則訊息」；B t=29 同步
- **輸入**：A t=30 以原憑證、原操作識別與「你好」重播
- **觀測通道**：HTTP；回應後由仍具資格席位以 `GET /api/online/rooms/{roomId}/messages` 首讀列表，並唯讀 savedGame 及 members
- **預期輸出**：200 原收據含序號 1 之「你好」；room.canAct=false、room.messages=[]、room.status=finished；B 仍只讀到一筆，savedGame 為 timeout 且 B 勝
- **必須不變**：A lastSeenAt=t0，原棋步相同
- **預期 Red**：重播回整個 messages 列表或新增一筆
- **需求依據**：FR-010、FR-013、FR-016、SC-005

#### BE-43 在線對手發言時保留已生效結果

- **類型**：TDD Slice
- **介面／seam**：B4 `POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止在線對手在另一席到期後發言漏掉裁定
- **前置條件**：Fixture「API 一則訊息」；B 在 t=29 同步；A t=0
- **輸入**：B 在 t=30 送新操作識別，messageText 為「還在」
- **觀測通道**：HTTP；先讀 savedGame 與 members，再用 B 唯讀 GET /api/online/rooms/{roomId}/messages
- **預期輸出**：200、room.status=finished、result=timeout、winnerMemberId=B；首讀有相同已保存結果，列表序號 2 為「還在」
- **必須不變**：原棋步及兩席在線時間 t0/t29
- **預期 Red**：發言成功但快照或唯讀結果仍 in_progress
- **需求依據**：FR-010、FR-012、FR-016

#### FE-09 房內聊天、房外拒絕、原頁重整

- **類型**：Acceptance Journey
- **介面／seam**：F4、B4 雙頁及房外頁
- **意圖**：防止房內訊息失序或外洩
- **前置條件**：Fixture「雙頁空盤」；小美開第三個獨立分頁
- **輸入**：
  1. 小明走第 1 欄，等小華頁看到第一手。
  2. 小明送「你好」；小華看到後送「收到」。
  3. 小美用房外 C 和該 roomId 查聊天；小華重整原頁。
- **觀測通道**：房內兩頁的盤、回合、聊天；小美的聊天 HTTP 回應
- **預期輸出**：
  1. 第 1 欄底格有小明棋子、手數 1，輪到小華。
  2. 兩頁皆依序顯示小明「你好」、小華「收到」。
  3. 小美 403 ROOM_FORBIDDEN、零則房內訊息；小華頁讀回同序同內容及原席。
- **必須不變**：發訊及重整後均保持第 1 手盤面、手數與小華回合
- **預期 Red**：重整後訊息順序顛倒或房外收到一則
- **需求依據**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-10 畫面依原文字顯示標記符號

- **類型**：TDD Slice
- **介面／seam**：F4 聊天清單
- **意圖**：防止將聊天標記當作元素解析
- **前置條件**：Fixture「雙頁空盤」
- **輸入**：小明送 `<b>將軍</b>`
- **觀測通道**：小華頁的訊息文字與可見元素
- **預期輸出**：訊息文字逐碼位等於 `<b>將軍</b>`，該聊天內容沒有由正文生成的 b 元素
- **必須不變**：棋盤仍空
- **預期 Red**：畫面只有加粗的「將軍」
- **需求依據**：FR-014、US3-3

#### FE-11 拒絕空白與超長時提示原因

- **類型**：TDD Slice
- **介面／seam**：F4 聊天輸入
- **意圖**：防止無效聊天缺少可理解的原因
- **前置條件**：Fixture「雙頁空盤」
- **輸入**：小明分別填兩個空格與 101 個「好」並按傳送
- **觀測通道**：輸入區、提示與原訊息列表
- **預期輸出**：各組依輸入顯示「請輸入訊息」或「訊息最多 100 字」，草稿保留
- **必須不變**：聊天室仍無訊息
- **預期 Red**：無提示或列表新增一筆
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機雙前景頁確認後 2 秒內看見該手與新回合 | Acceptance Journey | FE-01 | 規格有單手明確上限，可直接斷言，不需統計比例。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-02、BE-17、FE-06 |
| FR-003 | US1 | DB-02、BE-03、FE-01 |
| FR-004 | US1、US2 | BE-06、FE-01、FE-02、FE-07 |
| FR-005 | US1、US2 | DB-03、BE-06、BE-07、BE-08、BE-09、BE-10、BE-11、BE-15、DB-06、BE-19、BE-20、BT-01 |
| FR-006 | US1 | BE-12、BE-13、BE-14、FE-01 |
| FR-007 | US1 | BE-16、BE-17 |
| FR-008 | US2 | DB-08、DB-09、BE-27、BE-28、BE-29、BT-02、FE-08 |
| FR-009 | US2、US3 | DB-04、BE-18、BE-19、BE-24、BE-26、FE-07、BE-40 |
| FR-010 | US2、US3 | DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、BE-19、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-29、BT-01、BT-02、FE-07、BE-39、BE-40、BE-41、BE-42、BE-43 |
| FR-011 | US2 | DB-04、BE-23、BE-25、FE-07 |
| FR-012 | US3 | BE-30、BE-31、BE-32、BE-37、BE-38、BE-40、BE-43、FE-09 |
| FR-013 | US3 | BE-32、BE-33、BE-34、BE-35、BE-36、BE-39、BE-41、BE-42、FE-09、FE-11 |
| FR-014 | US3 | FE-10 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、BE-01、DB-04、DB-05、BE-23、BE-28、FE-07、BE-30、BE-31、BE-37、BE-38、FE-09 |
| FR-016 | US1、US2、US3 | DB-02、DB-03、BE-01、BE-02、BE-03、BE-04、BE-05、BE-06、BE-07、BE-17、DB-05、DB-06、DB-07、DB-08、DB-09、BE-20、BE-21、BE-22、BE-24、BE-29、BT-01、BT-02、BE-37、BE-38、BE-39、BE-42、BE-43 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | DB-03、BE-06、BE-07 |
| SC-004 | US2、US3 | BE-23、FE-07、BE-30、FE-09 |
| SC-005 | US3 | BE-30、BE-31、BE-36、BE-41、BE-42、FE-09 |

FR-005 的特殊拒絕由後端直接送出請求，畫面停用的欄位不會可靠觸發非法請求。FR-016 與 SC-003 的收據、並行和持久效果由後端與資料組精準重送和唯讀取證，前端不做相同的交易歸因。FR-014、FR-017、FR-018 在畫面組驗證，後端不主持瀏覽器文字渲染、本機模式或 CSS。NFR-001、SC-001、SC-002 需要真雙頁，因此直接在瀏覽器驗證。跨故事 FR-015 由 DB-01 至 DB-03、BE-23、BE-30 及 FE-09 驗原席、棋步、盤、結果或訊息恢復；FR-016 的並行與重送由各命令案例覆蓋。

## 風險與未涵蓋

- HTTP 的 online 設定可能同時啟用排程。時鐘控制不能獨立證明 HTTP 命令是第一個保存者。獨立 store 能驗層內提交，HTTP 仍驗精確錯誤、身分、收據及整合結果。聊天未見獨立 store 或 service 公開入口及排程控制，BE-39、BE-42、BE-43 的首讀只能證明當時已保存，仍可能由排程先寫，無法確認聊天命令完成該保存。
- 現有 `members` 只回仍在席者的時間；無公開查詢可驗離席後的時間值。離房案例以當前裁定與原席狀態驗可見行為。
- 參考宣告與合約不同，例如 room.code、canAct 與訊息收據。案例以合約為準，未以參考宣告宣稱已完成接線；也未確認交易中點的故障控制及前端可控交付舊回應的執行接線。
- 原人機細節只有規劃及參考描述，FE-04 驗進入、輪替與停用；策略強度無可比較的規格。
- 此為規劃文件。MySQL、HTTP、瀏覽器案例尚未實作或執行。
- DB-08 只能證明暫離對手沒有因離房取得逾時勝利。若離房成功後偷偷更新已離席席位的最後在線時間，`members` 首讀看不到該席，且尚無等價的獨立唯讀入口；不能把這項值列為已觀測。
- BE-24 的同步包含評估，能驗截止點與當前結果；若要單獨驗排程接線與各命令的延後處理順序，需要可控制排程觸發或可獨立查證寫入來源。DB-05 驗評估交易與已生效結果。
