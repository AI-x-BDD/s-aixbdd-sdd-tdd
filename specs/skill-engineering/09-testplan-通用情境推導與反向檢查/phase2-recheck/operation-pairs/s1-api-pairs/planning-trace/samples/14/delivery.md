# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`specs/001-connect-four-online/spec.md`, `specs/001-connect-four-online/plan.md`, `specs/001-connect-four-online/techstack.md`, `specs/001-connect-four-online/research.md`, `specs/001-connect-four-online/contracts/openapi.yaml`, `specs/001-connect-four-online/data/data-model.dbml`, `specs/001-connect-four-online/ui/plan.md`
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管、歷史對局清單。依 spec.md Out of Scope，首版採房碼邀請與原頁原身分恢復。
  - 獨立通知端點。plan.md 說明用 B3 的同步顯示房內狀態。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 提供雙席、棋步、兩頁操作及持久化 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 使用已確認一手的原棋局及兩位玩家 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用既有房間與期限語意，加入訊息保存及重整驗證 |

- 本次先建立房與棋局，再驗原身分續局，最後驗發訊息與續局期限的競合。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3.3 O1/O5、§4 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §2、§3.3 O2、§4–5 | US1 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3.3 O3、§4 | US2 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3.3 O4、§4–5 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom/joinRoom/markReady | US1 | 後端與 MySQL |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove | US1 | 後端與 MySQL |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom/leaveRoom；plan.md B3 定時評估 | US1、US2 | 後端與 MySQL |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage/listMessages | US3 | 後端與 MySQL |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml online_rooms、online_room_members、online_operation_receipts | US1、US2、US3 | 後端與 MySQL |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml online_games、online_moves | US1、US2 | 後端與 MySQL |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml online_room_presence | US2 | 後端與 MySQL |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml online_messages | US3 | 後端與 MySQL |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端與 MySQL | B1～B4、D1～D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL 8.4 | `mvn -f connect-four/backend/pom.xml verify` |
| 瀏覽器 | F1～F4 | Playwright Chromium、真 HTTP 服務 | `npm --prefix connect-four/frontend run test:e2e` |

來源為 research.md §1、§4 及 plan.md Source Code。以下是待建應用的規劃。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| 公開邊界 | 介面 | 可抓到 | 抓不到／可用時點 |
| --- | --- | --- | --- |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1 | 認證、准入、唯一開局、收據及快照 | 瀏覽器呈現；逐一於 US1 後端案例可用 |
| `POST /api/online/rooms/{roomId}/moves` | B2 | 運行中的授權、合法棋步和回應 | 後續寫入者是否補救；US1 後端行棋案例 |
| `POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/{roomId}/sync` | B3 | 離房及返回資格、快照 | sync 會續期或裁定，不能作業務唯讀；各自於 US1 離房及 US2 同步驗證 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4 | 房內授權、原文與排序；GET 可作訊息唯讀 | GET 無法讀出最後在線或棋局；US3 後端訊息案例 |
| OnlineRoomStore.registerRoom/joinRoom/ready/play/leave/sync | D1、D2、D3 | 最接近持久資料的公開命令候選，保留原身分雜湊與目前時間 | 宣告可讀，實際交易行為待驗。無 HTTP 授權轉接和 JSON |
| OnlineRoomStore.savedGame/moves/members | D1、D2、D3 | 以 SELECT 首讀已提交棋步、結果、在線與有效席位 | 不能觸發原操作或證明 HTTP 接線；從 US1 資料庫首案建立 |
| OnlineRoomStore.assessRooms(Clock) | B3、D2、D3 | 單獨評估、寫入歸因、微秒門檻 | 不驗 profile 中排程有啟用；US2 定時案 |
| OnlineRoomService.create/join/ready/play/leave/sync | B1、B2、B3 | 帶 Authorization 的直接服務候選 | 建構與排程隔離未證實；無 HTTP 層 |
| OnlineRoom.play/resign/evaluate/checkIn/snapshot | B2、B3 | 純棋局和時間規則候選 | 無房間身分授權、提交、回應及收據 |
| 房內訊息交易＋公開唯讀列表（待設計） | D4 | 原操作者、同房順序、去重及持久化 | 研究無獨立聊天宣告；規劃於 US3 第一案建立，方法名稱待設計 |
| 模式、等候房、欄按鈕、離房及聊天 UI | F1～F4 | 可操作性、同盤、回合、鎖定、錯誤與純文字 | 不能辨識背景寫入來源；於各故事旅程可用 |

### 反向檢查與公開邊界選擇

來源為同一功能的 contracts/openapi.yaml info、各路由、data/data-model.dbml D1～D4、plan.md B3、research.md §2～4 及專案 reference/connect-four 中的公開宣告與讀取摘錄。預先驗算錯誤操作可保留錯誤碼或快照，並由另一個同步或排程完成裁定。這會使 HTTP 案例及瀏覽器旅程誤通過，即使首讀本身使用唯讀 SELECT。以下 DB 案例保留原角色雜湊、時間、資格與房間交易，只啟動容器，原 HTTP 案仍檢查傳輸、授權轉接及回應。能接 DB 及刻意不啟 HTTP 的證據是 OnlineTestEnvironment 建構子、connect 與 startHttp 分離，OnlineRoomStore(Connections) 公開；只凍結 Clock 不能停止已啟動的排程。方法的實際執行效果由案例驗證。

| 情境及會漏過的錯誤 | 候選與選擇 | 保留的整合與首讀斷言 |
| --- | --- | --- |
| 過期輪到者落子；正確拒絕卻未提交裁定 | F2 會先停用；HTTP/Service 可能由排程代寫或沒有可靠接線；Domain 只計算；Store.play 同房、原雜湊、手數與時間皆可保持，採 DB-08 | BE-24 保留 HTTP。DB-08 首讀必須 timeout、小明勝，棋步不增 |
| 在線輪到者落子；只回已結束，沒有保存勝負 | HTTP/Service 排程同上，Domain 不提交；Store.play 原輪到且在線的小華採 DB-10 | BE-25 保留 HTTP；DB-10 首讀 timeout、小華勝 |
| 仍在期限內但暫離的輪到者落子；拒絕卻更新時間 | HTTP/Service 可能有背景寫入；Domain 無保存；Store.play 原暫離小華採 DB-11 | BE-26 保留 HTTP；DB-11 首讀時間不變、仍無勝方。欠缺可直接查已保存房間狀態的公開唯讀入口，只從 HTTP 驗 GAME_PAUSED |
| 過期者同步、對手在線；快照正確但沒保存 | F3 會附帶多次同步；HTTP/Service 不能獨立排除評估；Domain.checkIn 可算但不保存；Store.sync 原過期 A 採 DB-12 | BE-27 保留 HTTP；DB-12 首讀 timeout、小華勝及原時間 |
| 過期者同步、對手暫離仍有期限；誤續期／先判勝 | 同步候選如上一列，Store.sync 保留 B 不在線條件，採 DB-13 | BE-28 保留 HTTP；DB-13 首讀兩個時間及無勝方，回傳 paused |
| 合格暫離者同步返回、對手已到期；只顯示勝未保存 | 同步候選如上，Store.sync 原 B 同步而非用評估代替，採 DB-14 | BE-29 保留 HTTP；DB-14 首讀保存小華勝，A 時間不變 |
| 兩人皆到期；只回作廢未保存 | 同步候選如上，Store.sync 原 A 在共同界線呼叫，採 DB-15 | BE-30 保留 HTTP；DB-15 首讀作廢與雙方未續期 |
| 過期者離房；拒絕卻未保存 | F3 通常鎖住；HTTP/Service 可能由排程代寫；Domain.resign 無資格與提交；Store.leave 原過期 A，採 DB-09 | BE-31 保留 HTTP；DB-09 首讀勝方小華且 A 仍有效席、未續期 |
| 在線成員離房時對手過期；誤先判認輸或只釋位 | 同上，Store.leave 以在線 B 保持可離房資格，採 DB-16 | BE-32 保留 HTTP；DB-16 首讀小華 timeout 勝 |
| 有資格仍暫離成員離房；誤把該請求當返回 | 同上，Store.leave 原暫離 B，採 DB-17 | BE-33 保留 HTTP；DB-17 首讀 resignation、小明勝 |
| 過期者發訊；拒絕與時間正確但漏存裁定 | F4 可能先停用；HTTP POST 會走真授權但排程可能先寫；沒有等價 Service/Store 聊天宣告；GET 只讀訊息，Store 只讀可定位已持久化勝負，Domain/評估均不是原發訊操作 | BE-42 保留拒絕、原訊息、已存盤與期限；無可靠依據保證勝負來自 POST。D4 規劃入口目前沒有已證實的接線等價性 |
| 在線成員發訊、對手到期；提交訊息卻沒在該次交易存終局 | 同一組發訊候選，比較合法 B 寫入與裁定的原子效果。保留 HTTP；當前判定無法排除排程在訊息前已寫 | BE-43 留存訊息、結果與期限證據；寫入來源及同一提交未證明 |
| 暫離未到期成員發訊、對手到期；把發訊誤當返回 | POST 配合 GET 及 members 首讀可抓錯誤續期，因評估不能回退最後在線時間；不存在現成等價 Service/Store 發訊命令 | BE-44 無需新增邊界，首讀驗未續期、無勝方與原文 |
| 無玩家命令時定時評估；漏寫／錯判等待與作廢 | Scheduler 參考具 fixedDelay 與 online profile，沒有已查證的觸發控制；Domain.evaluate 無提交；Store.assessRooms(Clock) 入參符合評估語意 | DB-07、DB-18、DB-19 首讀分別確認 timeout、void、當對手未到期無終局，並固定原在線時間 |
| 名義拒絕但寫入棋步、文字或收據 | HTTP 錯誤配唯讀，DB CASE 另驗原子與去重；sync 可能評估而遮蓋時間效果，不作首讀 | BE-08～BE-13、BE-20 真資料首讀；BE-38～BE-41 房內唯讀列表；DB-04 與 DB-20 的操作收據和唯讀結果 |
| 晚回舊快照、重送或渲染造成掩蔽 | 測同房版本必須先交新再交舊；端到端保留本機正常運行；靜態雛形不能代替真服務 | FE-02、FE-09；序號比較包含房內兩頁重整及發訊者 |

## 測試資料與環境

### 環境

- **資料庫**：每案新建隔離 MySQL 8.4 容器，套用 Flyway 後開始。重啟個案在原容器中重啟 HTTP，保留資料和測試時鐘。資料庫測試可只建容器並直接組裝 OnlineRoomStore。
- **僅儲存層**：只啟動 MySQL 容器，以 OnlineRoomStore 的公開 JDBC 連線建構入口建立交易操作，保持 HTTP context 未啟動。門檻前記錄原時間，最後一個合法同步完成後不再發任何背景、頁面或觀測寫入。推進時間後只送案中唯一操作，返回後用另一連線先讀保存結果與有效席位。
- **時間**：T0 = 2026-12-13T00:00:00Z，精度為微秒。無逾時意圖的個案維持 T0；門檻案例依步驟推進。建立指定最後在線時間只由對應玩家同步或開局前的原准入寫入，不以改欄位代替。設定 +10s、+29s 的原席時，在必要時每不足 5 秒同步一次，另一席自 T0 不再同步。
- **先手**：測試設定小明固定先手。兩枚棋色從小明、小華實際 assignedSeat 對應；不假設 roomId、gameId、房碼的值。
- **參數**：A、B、C 分別是小明、小華、小美各分頁獨立產生的不透明高熵憑證。K1～K10 是每案新建的有效 UUID，K 指該次新 UUID，重送才沿用原值。R、G、房碼與座位 ID 取自建立、加入或開局回傳；儲存層註冊時識別值由呼叫方產生。摘要綁定原動作、目標與輸入。欄座標從左至右，列從底部向上。
- **瀏覽器**：Chromium 獨立情境及前景頁，同源測試前端 5194、後端 8194。同步量測無額外網路延遲，輸入當前玩家的一手，以同一單調時鐘讀兩端事件。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 儲存層單席房 | R、房碼、小明原席 | 依 DB-01 以小明、A、K1、T0 註冊 | US1 DB-01 之後 |
| 儲存層雙席房 | 小明、小華未準備 | 用「儲存層單席房」，小華用 B、K2、同房碼呼叫 joinRoom | US1 DB-02 之後 |
| 儲存層空局 | 小明先手的空盤 G | 用「儲存層雙席房」，兩席以 K4、K5 在 T0 準備 | US1 DB-03 之後 |
| 儲存層雙席一手 | G、欄 1 已落一手，小華下一手 | 用「儲存層空局」，小明以 K6、G、1、1、T0 呼叫 play | US1 DB-04 之後 |
| HTTP 雙席房 | 小明、小華與原房碼 | 依 BE-01 建房及加入 | US1 BE-01 之後 |
| HTTP 空局 | G、小明先手 | 用「HTTP 雙席房」，T0 兩席準備 K4、K5 | US1 BE-05 之後 |
| HTTP 一手局 | 小明底列欄 1，小華下一手 | 用「HTTP 空局」，小明在 T0 送 G、1、1、K6 | US1 BE-07 之後 |
| HTTP 第三欄滿局 | 欄 3 六顆紅黃相間，小明第 7 手 | 用「HTTP 空局」，依序雙席在欄 3 送第 1～6 手，各手新 K | US1 BE-07 之後 |
| HTTP 七手終局 | 小明第 1 欄直連四 | 用「HTTP 空局」，欄 1、2 交替到第 7 手，各手新 K | US1 BE-14 之後 |
| 瀏覽器空局 | 兩獨立頁面、小明先手 | 依 FE-01 建房、加入並雙方準備，停在空盤 | US1 FE-01 之後 |
| 瀏覽器一手局 | 原頁面保留且確認第 1 手 | 用「瀏覽器空局」，小明點欄 1 並等兩頁確認 | US1 FE-01 之後 |
| HTTP 含一則訊息 | 原對局一手，序號 1 是小明「你好」 | 用「HTTP 一手局」，小明以 K9 送「你好」，房內原席讀回 | US3 BE-37 之後 |

一手局為第 1 欄第 1 列、輪到小華下第 2 手。第三欄滿局兩席各 3 棋且無連四。兩個 42 手案例已按棋步逐步確認，直到最後一手前均無連四。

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

- 「等於」「相同」「保留」逐欄比對之前的公開值，棋盤依列欄完整比對；「恰好」同時比對項目和值與筆數；訊息和棋步有順序。
- 「包含／不含」指完整回應或頁面中具有／無該內容；結果中的勝方用該場已取得的席位識別比對；「空」依欄位合約比對空清單或 null。
- 「鎖盤」為所有落子控制禁用；「只」要求清單內外均比對；「首次」為目標操作返回後、其他業務寫入前的第一個讀取；「≤」包含等號。

### US1 與朋友從建房玩到終局

#### DB-01 建房持久化與原收據重播

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.registerRoom`
- **意圖**：防止建房持久化與原收據重播的規則失效。
- **前置條件**：環境「資料庫」「時間」「參數」
- **輸入**：以新房 R、系統產生房碼 C、新席 A、小明、A 雜湊、K1、小明建房摘要、T0 提交，重送相同參數。
- **觀測通道**：兩次 Admission 回傳及 `OnlineRoomStore.members(R)`
- **預期輸出**：兩次 roomId、memberId 與原收據相等，R 只含未準備的小明一席。
- **必須不變**：無，操作前無可保留狀態。
- **預期 Red**：重送分配了第二席或回傳另一房。
- **需求依據**：FR-001、FR-015、FR-016

#### DB-02 末席只能由一位訪客取得

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.joinRoom`
- **意圖**：防止末席只能由一位訪客取得的規則失效。
- **前置條件**：Fixture「儲存層單席房」
- **輸入**：小華用 B/K2，與小美用 C/K3，對同一房碼並行 joinRoom，摘要各綁定原姓名及房碼，時間 T0。
- **觀測通道**：`joinRoom` 回傳、獨立 `members(R)`
- **預期輸出**：兩次各自回應後重新讀，只有一方取得 Admission，新成員即該方且總席數為 2。
- **必須不變**：小明仍為原席。
- **預期 Red**：兩人皆取得成功 Admission。
- **需求依據**：FR-002、FR-016、US1-2

#### DB-03 雙席準備只保存一局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`OnlineRoomStore.ready`
- **意圖**：防止雙席準備只保存一局的規則失效。
- **前置條件**：Fixture「儲存層雙席房」
- **輸入**：小明與小華以各自雜湊和 K4/K5、原準備摘要、T0、先手固定小明，同時準備並重送 K5。
- **觀測通道**：回傳及獨立 `savedGame(R)`
- **預期輸出**：兩席準備，已帶棋局的回傳及 K5 重送所屬棋局，與獨立 savedGame(R) 的識別一致，持久棋局先手小明、棋步空、結果 in_progress，K5 重送原收據。
- **必須不變**：原雙席不變。
- **預期 Red**：第二次準備回不同棋局識別。
- **需求依據**：FR-003、FR-015、FR-016、US1-3

#### DB-04 同一手只提交一次

- **類型**：TDD Slice
- **介面／seam**：D2／`OnlineRoomStore.play`
- **意圖**：防止同一手只提交一次的規則失效。
- **前置條件**：Fixture「儲存層空局」
- **輸入**：小明以 A 雜湊並行送兩次 R、K6、同一落子摘要、G、1、1、T0。
- **觀測通道**：兩次回傳與獨立 `savedGame(R)`
- **預期輸出**：收據的 move 相等，持久棋步恰為第 1 手第 1 欄，盤面僅底列第 1 欄是小明棋色，下一手為小華。
- **必須不變**：原棋局識別、先手及 in_progress 不變。
- **預期 Red**：存到第二顆棋或快照跳過小華回合。
- **需求依據**：FR-004、FR-005、FR-015、FR-016、SC-003、US1-4

#### DB-05 等候離房清除準備

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.leave`
- **意圖**：防止等候離房清除準備的規則失效。
- **前置條件**：Fixture「儲存層雙席房」，小明以 K4 準備。
- **輸入**：小華以 B 雜湊、K7、離房摘要、T0 Clock 離開 R，重送原請求。
- **觀測通道**：leave 回傳、獨立 `members(R)` 首讀及後續 joinRoom 回傳
- **預期輸出**：原離開收據相同，小明 ready=false，小華無有效席。案例首讀後由小美以 C、K3、同房碼及暱稱「小美」加入，取得原有效空席。
- **必須不變**：離開與重送後首讀仍為小明的原席。以錯誤地刪除小明席的實作重查，此斷言會失敗。
- **預期 Red**：小明仍 ready=true。
- **需求依據**：FR-007、FR-016、US1-7

#### BE-01 原訪客使用房碼入房

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`、`POST /api/online/rooms/join`
- **意圖**：防止原訪客使用房碼入房的規則失效。
- **前置條件**：環境「資料庫」「參數」
- **輸入**：小明以 A 送 K1、nickname=小明。小華以 B 送 K2、code=建房回應房碼、nickname=小華。
- **觀測通道**：兩次 HTTP 回應
- **預期輸出**：兩次 201，room.id 及 code 相同，各自 youMemberId 分別對應小明、小華，不同座位。
- **必須不變**：無，操作前無可保留狀態。
- **預期 Red**：加入者取得另一間房或與房主同一座位。
- **需求依據**：FR-001、US1-1

#### BE-02 房滿拒絕第三席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止房滿拒絕第三席的規則失效。
- **前置條件**：Fixture「HTTP 雙席房」
- **輸入**：小美以 C 送 K3、原房碼、nickname=小美。
- **觀測通道**：HTTP 回應及獨立 `members(R)`
- **預期輸出**：409、ROOM_FULL。
- **必須不變**：仍為原雙席。
- **預期 Red**：回 201 並重新分配席位。
- **需求依據**：FR-002、US1-2

#### BE-03 不存在的房碼無法加入

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止不存在的房碼無法加入的規則失效。
- **前置條件**：環境「資料庫」「參數」空庫
- **輸入**：小美以 C 送 K3、code=Z91QK、nickname=小美。
- **觀測通道**：HTTP 回應
- **預期輸出**：404、ROOM_NOT_FOUND。
- **必須不變**：無，操作前無可保留狀態。
- **預期 Red**：回 201。
- **需求依據**：FR-002、US1-2

#### BE-04 收據鍵不可替換請求

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止收據鍵不可替換請求的規則失效。
- **前置條件**：Fixture「HTTP 雙席房」
- **輸入**：小明以相同 K1 改送 nickname=小美；另以原暱稱重送 K1。
- **觀測通道**：HTTP 兩次回應與獨立 `members(R)`
- **預期輸出**：變更請求 409、OPERATION_CONFLICT；原請求 201，receipt 等於第一次。
- **必須不變**：兩原席仍保留。
- **預期 Red**：變更請求回 201。
- **需求依據**：FR-016

#### BE-05 準備回應指出唯一開局

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止準備回應指出唯一開局的規則失效。
- **前置條件**：Fixture「HTTP 雙席房」
- **輸入**：小明送 K4；小華送 K5，再送同一 K5。
- **觀測通道**：HTTP 回應及 `savedGame(R)`
- **預期輸出**：均 200；第一席準備時 game=null，雙席準備時空盤，先手小明、手數 0；K5 回放同收據及同棋局。
- **必須不變**：原席識別不變。
- **預期 Red**：重送建立第二局。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-06 空房原房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止空房原房碼失效的規則失效。
- **前置條件**：Fixture「HTTP 雙席房」
- **輸入**：小明以 K7、小華以 K8 分別離開；小美用 K3、原房碼與 nickname=小美加入。
- **觀測通道**：HTTP 回應
- **預期輸出**：離開各 200，第三人加入 404、ROOM_NOT_FOUND。
- **必須不變**：無，操作前無可保留狀態。
- **預期 Red**：空房仍接受新加入。
- **需求依據**：FR-007、FR-002、US1-2、US1-7

#### BE-07 確認落子依重力並換手

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止確認落子依重力並換手的規則失效。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：小明送 K6、gameId=G、turnNumber=1、columnNumber=1。
- **觀測通道**：HTTP 回應與獨立 `savedGame(R)`
- **預期輸出**：200；receipt.move 為第 1 手第 1 欄第 1 列小明色；room.game.moveCount=1、turnNumber=2、currentMemberId=小華；持久棋步為第 1 手第 1 欄。
- **必須不變**：原棋局識別、先手及結果 in_progress 不變。
- **預期 Red**：棋子出現在頂列。
- **需求依據**：FR-004、FR-005、FR-015、US1-4

#### BE-08 錯誤玩家的請求遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止錯誤玩家的請求遭拒的規則失效。
- **前置條件**：Fixture「HTTP 空局」，兩席均在線。
- **輸入**：小華送新 K，gameId、turnNumber、columnNumber 分別為 G、1、1。
- **觀測通道**：HTTP 回應及獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`。
- **預期輸出**：409 WRONG_TURN。
- **必須不變**：首讀的棋局識別、已確認棋步、結果與勝方等於送出前的值。
- **預期 Red**：回 200 或保存了未授權的新棋步。
- **需求依據**：FR-005、US1-5

#### BE-09 錯誤手數的請求遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止錯誤手數的請求遭拒的規則失效。
- **前置條件**：Fixture「HTTP 空局」，兩席均在線。
- **輸入**：小明送新 K，gameId、turnNumber、columnNumber 分別為 G、2、1。
- **觀測通道**：HTTP 回應及獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`。
- **預期輸出**：409 STALE_TURN。
- **必須不變**：首讀的棋局識別、已確認棋步、結果與勝方等於送出前的值。
- **預期 Red**：回 200 或保存了未授權的新棋步。
- **需求依據**：FR-005、US1-5

#### BE-10 錯誤棋局的請求遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止錯誤棋局的請求遭拒的規則失效。
- **前置條件**：Fixture「HTTP 空局」，兩席均在線。
- **輸入**：小明送新 K，gameId、turnNumber、columnNumber 分別為 另一新 UUID、1、1。
- **觀測通道**：HTTP 回應及獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`。
- **預期輸出**：409 STALE_TURN。
- **必須不變**：首讀的棋局識別、已確認棋步、結果與勝方等於送出前的值。
- **預期 Red**：回 200 或保存了未授權的新棋步。
- **需求依據**：FR-005、US1-5

#### BE-11 滿欄的請求遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿欄的請求遭拒的規則失效。
- **前置條件**：Fixture「HTTP 第三欄滿局」，兩席均在線。
- **輸入**：小明送新 K，gameId、turnNumber、columnNumber 分別為 G、7、3。
- **觀測通道**：HTTP 回應及獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`。
- **預期輸出**：409 COLUMN_FULL。
- **必須不變**：首讀的棋局識別、已確認棋步、結果與勝方等於送出前的值。
- **預期 Red**：回 200 或保存了未授權的新棋步。
- **需求依據**：FR-005、US1-5

#### BE-12 越界的請求遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止越界的請求遭拒的規則失效。
- **前置條件**：Fixture「HTTP 空局」，兩席均在線。
- **輸入**：小明送新 K，gameId、turnNumber、columnNumber 分別為 G、1、0 與 G、1、8，獨立資料。
- **觀測通道**：HTTP 回應及獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`。
- **預期輸出**：400 INVALID_COLUMN。
- **必須不變**：首讀的棋局識別、已確認棋步、結果與勝方等於送出前的值。
- **預期 Red**：回 200 或保存了未授權的新棋步。
- **需求依據**：FR-005、US1-5

#### BE-13 房外行棋的請求遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止房外行棋的請求遭拒的規則失效。
- **前置條件**：Fixture「HTTP 空局」，兩席均在線。
- **輸入**：小美送新 K，gameId、turnNumber、columnNumber 分別為 G、1、1。
- **觀測通道**：HTTP 回應及獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`。
- **預期輸出**：403 ROOM_FORBIDDEN。
- **必須不變**：首讀的棋局識別、已確認棋步、結果與勝方等於送出前的值。
- **預期 Red**：回 200 或保存了未授權的新棋步。
- **需求依據**：FR-016

#### BE-14 直連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止直連四裁定的規則失效。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：兩席按當前回合輪流提交 G、第 1 至 7 手、欄序 1、2、1、2、1、2、1，每手新 K。
- **觀測通道**：每手回應及獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`。
- **預期輸出**：每手 200，末手前皆 in_progress；末手 game.result=connect_four，winnerMemberId=小明，moveCount=7，終局 currentMemberId 與 turnNumber 為 null；持久結果相同。
- **必須不變**：房與棋局識別不變。
- **預期 Red**：末手前錯判，或末手保存成其他結果。
- **需求依據**：FR-006、US1-6

#### BE-15 橫連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止橫連四裁定的規則失效。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：兩席按當前回合輪流提交 G、第 1 至 7 手、欄序 1、1、2、2、3、3、4，每手新 K。
- **觀測通道**：每手回應及獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`。
- **預期輸出**：每手 200，末手前皆 in_progress；末手 game.result=connect_four，winnerMemberId=小明，moveCount=7，終局 currentMemberId 與 turnNumber 為 null；持久結果相同。
- **必須不變**：房與棋局識別不變。
- **預期 Red**：末手前錯判，或末手保存成其他結果。
- **需求依據**：FR-006、US1-6

#### BE-16 右上斜連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止右上斜連四裁定的規則失效。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：兩席按當前回合輪流提交 G、第 1 至 13 手、欄序 1、2、2、3、7、3、3、4、7、4、6、4、4，每手新 K。
- **觀測通道**：每手回應及獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`。
- **預期輸出**：每手 200，末手前皆 in_progress；末手 game.result=connect_four，winnerMemberId=小明，moveCount=13，終局 currentMemberId 與 turnNumber 為 null；持久結果相同。
- **必須不變**：房與棋局識別不變。
- **預期 Red**：末手前錯判，或末手保存成其他結果。
- **需求依據**：FR-006、US1-6

#### BE-17 左上斜連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止左上斜連四裁定的規則失效。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：兩席按當前回合輪流提交 G、第 1 至 13 手、欄序 7、6、6、5、1、5、5、4、1、4、2、4、4，每手新 K。
- **觀測通道**：每手回應及獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`。
- **預期輸出**：每手 200，末手前皆 in_progress；末手 game.result=connect_four，winnerMemberId=小明，moveCount=13，終局 currentMemberId 與 turnNumber 為 null；持久結果相同。
- **必須不變**：房與棋局識別不變。
- **預期 Red**：末手前錯判，或末手保存成其他結果。
- **需求依據**：FR-006、US1-6

#### BE-18 滿盤和局裁定

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿盤和局裁定的規則失效。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：兩席按當前回合輪流提交 G、第 1 至 42 手、欄序 1、3、5、5、7、1、4、3、5、3、5、1、3、6、3、3、6、4、5、2、7、5、4、1、2、7、2、4、2、2、7、4、1、7、4、6、6、2、7、6、1、6，每手新 K。
- **觀測通道**：每手回應及獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`。
- **預期輸出**：每手 200，末手前皆 in_progress；末手 game.result=draw，winnerMemberId=null，moveCount=42，終局 currentMemberId 與 turnNumber 為 null；持久結果相同。
- **必須不變**：房與棋局識別不變。
- **預期 Red**：末手前錯判，或末手保存成其他結果。
- **需求依據**：FR-006、US1-6

#### BE-19 末格連四優先裁定

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止末格連四優先裁定的規則失效。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：兩席按當前回合輪流提交 G、第 1 至 42 手、欄序 5、6、4、1、4、6、5、2、1、4、3、3、4、2、7、4、7、4、1、5、3、7、2、1、3、1、1、3、5、3、6、6、6、2、5、5、2、7、7、7、2、6，每手新 K。
- **觀測通道**：每手回應及獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`。
- **預期輸出**：每手 200，末手前皆 in_progress；末手 game.result=connect_four，winnerMemberId=小華，moveCount=42，終局 currentMemberId 與 turnNumber 為 null；持久結果相同。
- **必須不變**：房與棋局識別不變。
- **預期 Red**：末手前錯判，或末手保存成其他結果。
- **需求依據**：FR-006、US1-6

#### BE-20 已終局拒絕改判

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止已終局拒絕改判的規則失效。
- **前置條件**：Fixture「HTTP 七手終局」
- **輸入**：小華以新 K 提交 G、8、2。
- **觀測通道**：HTTP 回應及獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`。
- **預期輸出**：409、GAME_FINISHED。
- **必須不變**：首讀的棋局識別、已確認棋步、結果與勝方等於送出前的值。
- **預期 Red**：讀到第 8 手或另一勝方。
- **需求依據**：FR-005、FR-016、US1-5

#### FE-01 兩頁共用一局並完成七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／模式選單、等候房、雙頁棋盤
- **意圖**：防止兩頁共用一局並完成七手直連四的規則失效。
- **前置條件**：環境「瀏覽器」「先手」
- **輸入**：
  1. 小明選「線上雙人」，填「暱稱」並按「建立房間」。
  2. 小華在另一頁填暱稱及所顯示房碼，按「加入房間」。
  3. 兩頁依序按「準備」。
  4. 依當前回合在欄 1、2、1、2、1、2、1 操作，每手待確認。
- **觀測通道**：兩頁房碼、席位、盤面、回合文字、勝方與欄按鈕
- **預期輸出**：
  1. 小明取得房碼與原席。
  2. 兩頁同房碼，各為自己的席位。
  3. 恰好開一局空盤，小明先手，只有小明可落。
  4. 兩頁 7 手，小明第 1 欄連四，皆顯示「小明獲勝」並鎖盤。
- **必須不變**：每步房碼及已存在的席位識別保留。
- **預期 Red**：兩頁不同勝方，或勝負後仍能落子。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到舊快照不回退

- **類型**：TDD Slice
- **介面／seam**：F2／雙頁棋盤
- **意圖**：防止晚到舊快照不回退的規則失效。
- **前置條件**：Fixture「瀏覽器空局」
- **輸入**：延後小華頁空盤同步回應，讓小明落第 1 欄且小華已看到第 1 手，再交付舊回應。
- **觀測通道**：小華頁盤面、手數、回合
- **預期輸出**：第 1 手仍在底列第 1 欄；仍顯示「輪到你了」。
- **必須不變**：已確認盤面與控制保持新快照。
- **預期 Red**：第 1 手消失，且回合回到小明。
- **需求依據**：FR-004、US1-4

#### FE-03 同機雙人可繼續操作

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止同機雙人可繼續操作的規則失效。
- **前置條件**：環境「瀏覽器」
- **輸入**：選「同機雙人」，依序操作第 1、2 欄
- **觀測通道**：棋盤、席位及可用控制
- **預期輸出**：第 1、2 欄底列分別紅、黃，回到紅方。
- **必須不變**：無，操作前無可保留狀態。
- **預期 Red**：既有模式無法完成首輪。
- **需求依據**：FR-017、US1-8

#### FE-04 人機對戰可繼續操作

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止人機對戰可繼續操作的規則失效。
- **前置條件**：環境「瀏覽器」
- **輸入**：選「人機對戰」，玩家落第 1 欄
- **觀測通道**：棋盤、席位及可用控制
- **預期輸出**：顯示玩家與電腦，電腦走棋期間鎖定；完成後恰有雙方各一棋。
- **必須不變**：無，操作前無可保留狀態。
- **預期 Red**：既有模式無法完成首輪。
- **需求依據**：FR-017、US1-8

#### FE-05 線上棋盤採指定樣式

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上棋盤採指定樣式的規則失效。
- **前置條件**：Fixture「瀏覽器空局」
- **輸入**：依回合操作第 1、2 欄，使用鍵盤焦點進入可用欄。
- **觀測通道**：頁面計算樣式、棋子顏色、焦點及席位文字
- **預期輸出**：背景 #0B1630；紅 #F76472、黃 #FFD15C；字體堆疊 system-ui、-apple-system、BlinkMacSystemFont、sans-serif；可用欄可聚焦且席位有文字名稱。
- **必須不變**：無，操作前無可保留狀態。
- **預期 Red**：棋色或背景與指定值不符。
- **需求依據**：FR-018、US1-8

#### FE-06 對手在 2 秒內看到新盤與回合

- **類型**：TDD Slice
- **介面／seam**：F2／雙頁真服務
- **意圖**：防止對手在 2 秒內看到新盤與回合的規則失效。
- **前置條件**：Fixture「瀏覽器空局」，環境「瀏覽器」
- **輸入**：小明落第 1 欄；用同一單調時鐘記錄成功回應可見時刻及小華頁同時呈現棋子與新回合的首次時刻。
- **觀測通道**：落子 200 與小華頁欄 1 棋子及「輪到你了」
- **預期輸出**：兩時刻差 ≤ 2 秒。
- **必須不變**：無，操作前無可保留狀態。
- **預期 Red**：第 1 手或新回合在成功回應後超過 2 秒才出現。
- **需求依據**：NFR-001、SC-002、US1-4

### US2 離線後在期限內續局

#### DB-06 原玩家在期限前同步會續期

- **類型**：TDD Slice
- **介面／seam**：D3／`OnlineRoomStore.sync`
- **意圖**：防止原玩家在期限前同步會續期的規則失效。
- **前置條件**：環境「僅儲存層」，Fixture「儲存層雙席一手」；小明最後 T0，小華於 T0+29s 同步。
- **輸入**：小明以原 A 雜湊、R、T0+29.999999s Clock 同步。
- **觀測通道**：同步回傳及獨立 `members(R)`、`savedGame(R)`
- **預期輸出**：回原席並恢復 playing，小明 lastSeenAt=T0+29.999999s；小華仍為 T0+29s。
- **必須不變**：原棋步及先手保留，公開回傳仍是小華第 2 手。
- **預期 Red**：期限前返回被拒或原時間未更新。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-3

#### DB-07 定時評估獨立保存逾時

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`
- **意圖**：防止定時評估獨立保存逾時的規則失效。
- **前置條件**：環境「僅儲存層」，Fixture「儲存層雙席一手」；小明最後 T0，小華於 T0+29s 同步。
- **輸入**：使時鐘到 T0+30s，僅評估一次。
- **觀測通道**：獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`
- **預期輸出**：首次保存的結果為 timeout、勝方小華；無玩家同步。
- **必須不變**：原棋步保留，時間仍為 T0、T0+29s。
- **預期 Red**：首讀仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-08 拒絕的落子仍保存該時點裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止拒絕的落子仍保存該時點裁定的規則失效。
- **前置條件**：環境「僅儲存層」，Fixture「儲存層雙席一手」；小華輪到，小明於 T0+29s 同步，小華最後 T0。
- **輸入**：小華用 B 雜湊、新 K、原落子摘要送 R、G、2、2、T0+30s。
- **觀測通道**：命令回傳後獨立 獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`
- **預期輸出**：落子拒絕；首次保存為 timeout、勝方小明。
- **必須不變**：只持久化第 1 手第 1 欄，依重力原為第 1 列，原棋局識別保留。兩席最後確認時間不變。
- **預期 Red**：拒絕落子但 savedGame 仍 in_progress。
- **需求依據**：FR-005、FR-010、FR-015、US2-4

#### DB-09 到期離房拒絕仍保存裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止到期離房拒絕仍保存裁定的規則失效。
- **前置條件**：環境「僅儲存層」，Fixture「儲存層雙席一手」；小明最後 T0，小華於 T0+29s 同步。
- **輸入**：小明以 A 雜湊、新 K、離房摘要及 T0+30s Clock 離開 R。
- **觀測通道**：命令回傳後獨立 獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`
- **預期輸出**：離房拒絕，保存 timeout、小華獲勝。
- **必須不變**：只持久化第 1 手第 1 欄，依重力原為第 1 列，原棋局識別保留。兩席有效且時間不變。
- **預期 Red**：命令拒絕但首讀仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-10 在線落子以前置逾時優先

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止在線落子以前置逾時優先的規則失效。
- **前置條件**：環境「僅儲存層」，Fixture「儲存層雙席一手」；最後確認在線為 小華 T0+29s，小明 T0。
- **輸入**：小華執行 play，輸入 R、B、新 K、原落子摘要、G、2、2、T0+30s。目標指令為推到門檻後唯一寫入。
- **觀測通道**：原命令的公開回傳及返回後的第一筆獨立連線業務唯讀 獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`。
- **預期輸出**：拒絕落子且保存 timeout、小華勝。
- **必須不變**：只持久化第 1 手第 1 欄，依重力原為第 1 列，原棋局識別保留。時間皆不變。
- **預期 Red**：拒絕但首讀 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-11 暫離輪到者落子仍等待

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止暫離輪到者落子仍等待的規則失效。
- **前置條件**：環境「僅儲存層」，Fixture「儲存層雙席一手」；最後確認在線為 小華 T0+10s，小明 T0。
- **輸入**：小華執行 play，輸入 R、B、新 K、原落子摘要、G、2、2、T0+30s。目標指令為推到門檻後唯一寫入。
- **觀測通道**：原命令的公開回傳及返回後的第一筆獨立連線業務唯讀 獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`。
- **預期輸出**：拒絕落子，savedGame 結果 in_progress、無勝方。
- **必須不變**：只持久化第 1 手第 1 欄，依重力原為第 1 列，原棋局識別保留。時間皆不變。
- **預期 Red**：落子被保存或最後在線被刷新。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-12 過期者同步應保存在線對手勝利

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止過期者同步應保存在線對手勝利的規則失效。
- **前置條件**：環境「僅儲存層」，Fixture「儲存層雙席一手」；最後確認在線為 小華 T0+29s，小明 T0。
- **輸入**：小明執行 sync，輸入 R、A、T0+30s Clock。目標指令為推到門檻後唯一寫入。
- **觀測通道**：原命令的公開回傳及返回後的第一筆獨立連線業務唯讀 獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`。
- **預期輸出**：併讀回原身分、finished、timeout、小華勝。
- **必須不變**：只持久化第 1 手第 1 欄，依重力原為第 1 列，原棋局識別保留。時間皆不變。
- **預期 Red**：快照已裁定但首次保存 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-13 過期者同步不使等待終局

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止過期者同步不使等待終局的規則失效。
- **前置條件**：環境「僅儲存層」，Fixture「儲存層雙席一手」；最後確認在線為 小華 T0+10s，小明 T0。
- **輸入**：小明執行 sync，輸入 R、A、T0+30s Clock。目標指令為推到門檻後唯一寫入。
- **觀測通道**：原命令的公開回傳及返回後的第一筆獨立連線業務唯讀 獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`。
- **預期輸出**：回傳 paused，savedGame 結果 in_progress、無勝方。
- **必須不變**：只持久化第 1 手第 1 欄，依重力原為第 1 列，原棋局識別保留。時間皆不變。
- **預期 Red**：小明最後在線變 T0+30s 或先判小華勝。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-14 未到期的一方同步返回應保存勝利

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止未到期的一方同步返回應保存勝利的規則失效。
- **前置條件**：環境「僅儲存層」，Fixture「儲存層雙席一手」；最後確認在線為 小華 T0+10s，小明 T0。
- **輸入**：小華執行 sync，輸入 R、B、T0+30s Clock。目標指令為推到門檻後唯一寫入。
- **觀測通道**：原命令的公開回傳及返回後的第一筆獨立連線業務唯讀 獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`。
- **預期輸出**：回傳 finished，保存 timeout、小華勝。
- **必須不變**：只持久化第 1 手第 1 欄，依重力原為第 1 列，原棋局識別保留。小明時間仍 T0。
- **預期 Red**：快照顯示勝負但首次保存 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-15 兩席皆過期同步作廢須已保存

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止兩席皆過期同步作廢須已保存的規則失效。
- **前置條件**：環境「僅儲存層」，Fixture「儲存層雙席一手」；兩組房：雙席 T0；或小明 T0、小華 T0+10s。第二組在 T0+30s 由小明同步一次並首次唯讀確認仍無勝方，然後兩席停止所有同步。
- **輸入**：小明執行 sync，輸入 R、A、T0+30s Clock（雙席 T0）或 A、T0+40s Clock（相隔 10 秒）。目標同步為最後一席屆滿後首次寫入。
- **觀測通道**：原命令的公開回傳及返回後的第一筆獨立連線業務唯讀 獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`。
- **預期輸出**：回傳 finished，保存 void、無勝方。
- **必須不變**：只持久化第 1 手第 1 欄，依重力原為第 1 列，原棋局識別保留。時間皆不變。
- **預期 Red**：快照作廢但首次保存 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-16 在線者離房須先保存自己的逾時勝利

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止在線者離房須先保存自己的逾時勝利的規則失效。
- **前置條件**：環境「僅儲存層」，Fixture「儲存層雙席一手」；最後確認在線為 小華 T0+29s，小明 T0。
- **輸入**：小華執行 leave，輸入 R、B、新 K、原離房摘要、T0+30s Clock。目標指令為推到門檻後唯一寫入。
- **觀測通道**：原命令的公開回傳及返回後的第一筆獨立連線業務唯讀 獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`。
- **預期輸出**：離開已裁定房，保存 timeout、小華勝。
- **必須不變**：只持久化第 1 手第 1 欄，依重力原為第 1 列，原棋局識別保留。小明原席及 T0 不變。
- **預期 Red**：首次保存 resignation、小明勝。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-17 暫離仍有資格者離開保存認輸

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止暫離仍有資格者離開保存認輸的規則失效。
- **前置條件**：環境「僅儲存層」，Fixture「儲存層雙席一手」；最後確認在線為 小華 T0+10s，小明 T0。
- **輸入**：小華執行 leave，輸入 R、B、新 K、原離房摘要、T0+30s Clock。目標指令為推到門檻後唯一寫入。
- **觀測通道**：原命令的公開回傳及返回後的第一筆獨立連線業務唯讀 獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`。
- **預期輸出**：保存 resignation、小明勝；小華不再有有效席。
- **必須不變**：只持久化第 1 手第 1 欄，依重力原為第 1 列，原棋局識別保留。小明原席及 T0 不變。
- **預期 Red**：首次保存 timeout、小華勝。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-18 定時且雙方到期獨立保存作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`
- **意圖**：防止定時且雙方到期獨立保存作廢的規則失效。
- **前置條件**：環境「僅儲存層」，Fixture「儲存層雙席一手」；雙席 T0；第二組小明 T0、小華 T0+10s，T0+30s 先執行一次評估且獨立首讀仍無勝方。
- **輸入**：定時評估者執行 assessRooms，輸入 T0+30s Clock 或第二組 T0+40s Clock。兩組都只執行該門檻的單次評估。
- **觀測通道**：原命令的公開回傳及返回後的第一筆獨立連線業務唯讀 獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`。
- **預期輸出**：保存 void、無勝方。
- **必須不變**：只持久化第 1 手第 1 欄，依重力原為第 1 列，原棋局識別保留。時間皆不變。
- **預期 Red**：首次保存 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-19 定時只可等待尚未到期的一席

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`
- **意圖**：防止定時只可等待尚未到期的一席的規則失效。
- **前置條件**：環境「僅儲存層」，Fixture「儲存層雙席一手」；最後確認在線為 小華 T0+10s，小明 T0。
- **輸入**：定時評估者執行 assessRooms，輸入 T0+30s Clock。目標指令為推到門檻後唯一寫入。
- **觀測通道**：原命令的公開回傳及返回後的第一筆獨立連線業務唯讀 獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`。
- **預期輸出**：首次保存 in_progress、無勝方。
- **必須不變**：只持久化第 1 手第 1 欄，依重力原為第 1 列，原棋局識別保留。時間皆不變。
- **預期 Red**：首次保存 timeout 或 void。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-21 主動離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止主動離開判認輸的規則失效。
- **前置條件**：Fixture「HTTP 一手局」，兩席在線。
- **輸入**：小明用 K7 離開；同確認內容重送 K7。
- **觀測通道**：HTTP 及 獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`
- **預期輸出**：兩次 200，原收據相同，room=null；savedGame 為 resignation、小華獲勝。
- **必須不變**：只持久化第 1 手第 1 欄，依重力原為第 1 列，原棋局識別保留。
- **預期 Red**：留盤可玩或第二次改判。
- **需求依據**：FR-008、FR-015、FR-016、US2-1

#### BE-22 暫離界線含 5 秒

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止暫離界線含 5 秒的規則失效。
- **前置條件**：Fixture「HTTP 一手局」，小明最後 T0，兩條獨立資料。
- **輸入**：小華在 T0+4.999999s 或 T0+5s 用原身分同步。
- **觀測通道**：HTTP 回應及獨立 members(R)
- **預期輸出**：較早時小明 online 且 playing；恰達時小明 away、paused。
- **必須不變**：小明 lastSeenAt=T0；棋步及勝方維持。
- **預期 Red**：達 5 秒仍為 playing。
- **需求依據**：FR-009、US2-2

#### BE-23 暫停中在線輪到者不能落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止暫停中在線輪到者不能落子的規則失效。
- **前置條件**：Fixture「HTTP 一手局」，小明最後 T0，小華於 T0+5s 同步，並輪到小華。
- **輸入**：小華用新 K 提交 G、2、2。
- **觀測通道**：HTTP 及 獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`
- **預期輸出**：409、GAME_PAUSED。
- **必須不變**：只持久化第 1 手第 1 欄，依重力原為第 1 列，原棋局識別保留。結果、勝方與在線時間維持。
- **預期 Red**：回 200 或把第 2 手寫入。
- **需求依據**：FR-009、FR-010、US2-2

#### BE-24 到期輪到者不能行棋

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止到期輪到者不能行棋的規則失效。
- **前置條件**：Fixture「HTTP 一手局」；最後確認在線為 小明 T0+29s，小華 T0，輪到小華；時鐘推到 T0+30s。
- **輸入**：小華以原分頁身分執行，輸入 G、2、2。
- **觀測通道**：HTTP 回應與第一個業務唯讀 獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`；首讀前不發另一個同步。
- **預期輸出**：403 RECONNECT_EXPIRED；timeout、小明勝。
- **必須不變**：只持久化第 1 手第 1 欄，依重力原為第 1 列，原棋局識別保留。雙席與時間不變。
- **預期 Red**：仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-25 到期後在線輪到者不能下下一手

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止到期後在線輪到者不能下下一手的規則失效。
- **前置條件**：Fixture「HTTP 一手局」；最後確認在線為 小華 T0+29s，小明 T0，輪到小華；時鐘推到 T0+30s。
- **輸入**：小華以原分頁身分執行，輸入 G、2、2。
- **觀測通道**：HTTP 回應與第一個業務唯讀 獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`；首讀前不發另一個同步。
- **預期輸出**：409 GAME_FINISHED；timeout、小華勝。
- **必須不變**：只持久化第 1 手第 1 欄，依重力原為第 1 列，原棋局識別保留。雙席與時間不變。
- **預期 Red**：落下第 2 手或仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-26 到期後暫離輪到者不能行棋

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止到期後暫離輪到者不能行棋的規則失效。
- **前置條件**：Fixture「HTTP 一手局」；最後確認在線為 小華 T0+10s，小明 T0，輪到小華；時鐘推到 T0+30s。
- **輸入**：小華以原分頁身分執行，輸入 G、2、2。
- **觀測通道**：HTTP 回應與第一個業務唯讀 獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`；首讀前不發另一個同步。
- **預期輸出**：409 GAME_PAUSED；仍 in_progress、無勝方。
- **必須不變**：只持久化第 1 手第 1 欄，依重力原為第 1 列，原棋局識別保留。雙席與時間不變。
- **預期 Red**：落下第 2 手或提前裁定。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-27 到期席仍能讀逾時勝負

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止到期席仍能讀逾時勝負的規則失效。
- **前置條件**：Fixture「HTTP 一手局」；最後確認在線為 小華 T0+29s，小明 T0；時鐘推到 T0+30s。
- **輸入**：小明以原分頁身分執行，輸入 無 body。
- **觀測通道**：HTTP 回應與第一個業務唯讀 獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`；首讀前不發另一個同步。
- **預期輸出**：200、finished、timeout、小華勝、canAct=false。
- **必須不變**：只持久化第 1 手第 1 欄，依重力原為第 1 列，原棋局識別保留。雙席與時間不變。
- **預期 Red**：將小明續期。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-28 到期席僅能讀等待

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止到期席僅能讀等待的規則失效。
- **前置條件**：Fixture「HTTP 一手局」；最後確認在線為 小華 T0+10s，小明 T0；時鐘推到 T0+30s。
- **輸入**：小明以原分頁身分執行，輸入 無 body。
- **觀測通道**：HTTP 回應與第一個業務唯讀 獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`；首讀前不發另一個同步。
- **預期輸出**：200、paused、in_progress、無勝方、canAct=false。
- **必須不變**：只持久化第 1 手第 1 欄，依重力原為第 1 列，原棋局識別保留。雙席與時間不變。
- **預期 Red**：先給小華勝或刷新小明時間。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-29 仍在期限內返回使對手到期裁定生效

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止仍在期限內返回使對手到期裁定生效的規則失效。
- **前置條件**：Fixture「HTTP 一手局」；最後確認在線為 小華 T0+10s，小明 T0；時鐘推到 T0+30s。
- **輸入**：小華以原分頁身分執行，輸入 無 body。
- **觀測通道**：HTTP 回應與第一個業務唯讀 獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`；首讀前不發另一個同步。
- **預期輸出**：200、finished、timeout、小華勝。
- **必須不變**：只持久化第 1 手第 1 欄，依重力原為第 1 列，原棋局識別保留。小明最後時間仍 T0。
- **預期 Red**：續期後仍維持等待。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-30 雙方恰好到期即作廢

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止雙方恰好到期即作廢的規則失效。
- **前置條件**：Fixture「HTTP 一手局」；最後確認在線為 雙席 T0；時鐘推到 T0+30s。
- **輸入**：小明以原分頁身分執行，輸入 無 body。
- **觀測通道**：HTTP 回應與第一個業務唯讀 獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`；首讀前不發另一個同步。
- **預期輸出**：200、finished、void、無勝方。
- **必須不變**：只持久化第 1 手第 1 欄，依重力原為第 1 列，原棋局識別保留。雙席與時間不變。
- **預期 Red**：將小明續期或授予任一勝方。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-31 到期席離房仍保存逾時

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止到期席離房仍保存逾時的規則失效。
- **前置條件**：Fixture「HTTP 一手局」；最後確認在線為 小華 T0+29s，小明 T0；時鐘推到 T0+30s。
- **輸入**：小明以原分頁身分執行，輸入 新 K。
- **觀測通道**：HTTP 回應與第一個業務唯讀 獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`；首讀前不發另一個同步。
- **預期輸出**：403 RECONNECT_EXPIRED；timeout、小華勝。
- **必須不變**：只持久化第 1 手第 1 欄，依重力原為第 1 列，原棋局識別保留。雙席與時間不變。
- **預期 Red**：仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-32 在線者離房前逾時已優先裁定

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止在線者離房前逾時已優先裁定的規則失效。
- **前置條件**：Fixture「HTTP 一手局」；最後確認在線為 小華 T0+29s，小明 T0；時鐘推到 T0+30s。
- **輸入**：小華以原分頁身分執行，輸入 新 K。
- **觀測通道**：HTTP 回應與第一個業務唯讀 獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`；首讀前不發另一個同步。
- **預期輸出**：200；保存 timeout、小華勝。
- **必須不變**：只持久化第 1 手第 1 欄，依重力原為第 1 列，原棋局識別保留。小明原席與時間保留。
- **預期 Red**：改判 resignation、小明勝。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-33 仍具資格的暫離成員可以認輸

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止仍具資格的暫離成員可以認輸的規則失效。
- **前置條件**：Fixture「HTTP 一手局」；最後確認在線為 小華 T0+10s，小明 T0；時鐘推到 T0+30s。
- **輸入**：小華以原分頁身分執行，輸入 新 K。
- **觀測通道**：HTTP 回應與第一個業務唯讀 獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`；首讀前不發另一個同步。
- **預期輸出**：200；保存 resignation、小明勝。
- **必須不變**：只持久化第 1 手第 1 欄，依重力原為第 1 列，原棋局識別保留。小明原席與時間保留。
- **預期 Red**：把小華視為返回並判小華勝。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-34 定時與返回皆不得覆寫終局

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`、D2／`OnlineRoomStore.assessRooms`
- **意圖**：防止定時與返回皆不得覆寫終局的規則失效。
- **前置條件**：Fixture「HTTP 七手終局」，原勝方小明。
- **輸入**：Clock 推到 T0+30s，定時評估該房，小華以原憑證返回。
- **觀測通道**：HTTP 回應及 獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`
- **預期輸出**：200，顯示原 connect_four、小明勝。
- **必須不變**：保存棋局、7 手、勝方與結果保留。
- **預期 Red**：先前連四被改成 void。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-35 服務重啟保留原局與輪替

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止服務重啟保留原局與輪替的規則失效。
- **前置條件**：Fixture「HTTP 一手局」，環境「資料庫」「時間」
- **輸入**：T0+10s 重啟 HTTP 服務，沿用原容器；同時把服務時間維持 T0+10s。先小華再小明以原憑證同步。
- **觀測通道**：兩次 HTTP 回應及 獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`
- **預期輸出**：兩次 200，原房、原座、棋局 G 不變，第二次同步回 playing，手數 1，輪到小華。另用同一個重啟環境在期限界線重跑 BE-27 的時程，原過期玩家不得藉重啟續期。
- **必須不變**：只持久化第 1 手第 1 欄，依重力原為第 1 列，原棋局識別保留。勝方仍無。
- **預期 Red**：重啟後分配新席或回空盤。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-36 房碼不能取回已開局座位

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止房碼不能取回已開局座位的規則失效。
- **前置條件**：Fixture「HTTP 一手局」，小明暫離。
- **輸入**：小美用 C 送 K3、原 code、nickname=小明，提交加入。
- **觀測通道**：HTTP 回應和獨立 members(R)、savedGame(R)
- **預期輸出**：409、ROOM_UNAVAILABLE。
- **必須不變**：小明、小華原身分與座位相同，棋局識別與第 1 手保留。
- **預期 Red**：陌生分頁取得小明席。
- **需求依據**：FR-011、FR-016、US2-3

#### FE-07 原分頁重連或見到逾時裁定

- **類型**：Acceptance Journey
- **介面／seam**：F3／隔離雙頁、原分頁重整
- **意圖**：防止原分頁重連或見到逾時裁定的規則失效。
- **前置條件**：Fixture「瀏覽器一手局」，兩個獨立房分別測回歸、到期。
- **輸入**：
  1. 隔離小明網路，小華仍連線；將最後確認時間推到 5 秒。
  2. 第一房在 T0+29s 還原連線並重整原分頁。
  3. 第二房把小明最後確認時間推到恰好 30 秒，小華保持在線，再接回小明。
- **觀測通道**：雙頁棋盤、房碼、玩家名字、回合、鎖盤與提示。
- **預期輸出**：
  1. 小華看到「等待重連」，所有欄禁用。
  2. 第一房恢復原房原席，仍只有第 1 手，輪到小華。
  3. 第二房顯示小華勝及對手重連逾時，兩頁棋盤鎖定且不再恢復。
- **必須不變**：雙房已確認棋步仍只有第 1 手。
- **預期 Red**：到期後小明仍可行棋，或期限前重整丟失既有盤面。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-08 原頁離房確認後對手鎖盤

- **類型**：TDD Slice
- **介面／seam**：F3／「離開房間」
- **意圖**：防止原頁離房確認後對手鎖盤的規則失效。
- **前置條件**：Fixture「瀏覽器一手局」
- **輸入**：小明點「離開房間」，確認「離開將判為認輸」。
- **觀測通道**：小華頁結果與落子控制
- **預期輸出**：「小華獲勝。小明已認輸」，全部落子欄停用。
- **必須不變**：保留第 1 手。
- **預期 Red**：小華仍可落子。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

#### DB-20 房鎖內保存唯一訊息次序

- **類型**：TDD Slice
- **介面／seam**：D4／待實作的房內訊息交易與唯讀列表
- **意圖**：防止房鎖內保存唯一訊息次序的規則失效。
- **前置條件**：Fixture「儲存層雙席一手」
- **輸入**：原 A、B 以 K9、K10 併送「你好」、「收到」，再用原 K9 重送。
- **觀測通道**：交易回應、公開唯讀列表以及 savedGame(R)
- **預期輸出**：只有兩筆，sequenceNumber 為 1、2；收據對應各自發訊者及字串，K9 重播原序號。
- **必須不變**：只持久化第 1 手第 1 欄，依重力原為第 1 列，原棋局識別保留。遊戲仍 in_progress。
- **預期 Red**：同一 K9 保存第二則「你好」。
- **需求依據**：FR-012、FR-015、FR-016

#### BE-37 合法字數與內容保持原樣

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止合法字數與內容保持原樣的規則失效。
- **前置條件**：Fixture「HTTP 一手局」；每組用新房。
- **輸入**：小明以 K9 sendMessage，messageText 分別為 1、99、100 個「𠮷」，以及含前後空格的「 好 」。原操作重送沿用 K9 及相同字串，先確認已收到第一次回應，再以相同請求驗回原序號。
- **觀測通道**：HTTP 回應、房內兩位原席各自 GET、獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`
- **預期輸出**：POST 200、兩 GET 200；各 GET 恰一筆，對應發送小明，sequenceNumber=1，字串完整等於原輸入。重送後列表仍恰一筆，原收據相同。
- **必須不變**：只持久化第 1 手第 1 欄，依重力原為第 1 列，原棋局識別保留。輪替及兩席時間不變。
- **預期 Red**：100 個補充平面字被當成 200 字拒絕，或文字被裁切。
- **需求依據**：FR-012、FR-013、FR-014、FR-015、SC-005、US3-1、FR-016

#### BE-38 純空白不新增訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止純空白不新增訊息的規則失效。
- **前置條件**：Fixture「HTTP 含一則訊息」
- **輸入**：小明以新 K 送 messageText=兩個空格。
- **觀測通道**：命令回應、原席 GET 及 獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`
- **預期輸出**：400 MESSAGE_BLANK。
- **必須不變**：原訊息只有第 1 則「你好」，順序、原發訊者和棋步保持。
- **預期 Red**：GET 出現第二則訊息。
- **需求依據**：FR-013、US3-2

#### BE-39 超長文字不新增訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止超長文字不新增訊息的規則失效。
- **前置條件**：Fixture「HTTP 含一則訊息」
- **輸入**：小明以新 K 送 messageText=101 個「好」。
- **觀測通道**：命令回應、原席 GET 及 獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`
- **預期輸出**：400 MESSAGE_TOO_LONG。
- **必須不變**：原訊息只有第 1 則「你好」，順序、原發訊者和棋步保持。
- **預期 Red**：GET 出現第二則訊息。
- **需求依據**：FR-013、US3-2

#### BE-40 房外寫入不新增訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外寫入不新增訊息的規則失效。
- **前置條件**：Fixture「HTTP 含一則訊息」
- **輸入**：小美以新 K 送 messageText=「你好」。
- **觀測通道**：命令回應、原席 GET 及 獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`
- **預期輸出**：403 ROOM_FORBIDDEN。
- **必須不變**：原訊息只有第 1 則「你好」，順序、原發訊者和棋步保持。
- **預期 Red**：GET 出現第二則訊息。
- **需求依據**：FR-013、US3-2

#### BE-41 房外不能讀取聊天

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外不能讀取聊天的規則失效。
- **前置條件**：Fixture「HTTP 含一則訊息」
- **輸入**：小美用 C 讀該房。
- **觀測通道**：小美回應及原席 GET
- **預期輸出**：403、ROOM_FORBIDDEN，回應不含房內訊息。
- **必須不變**：原席仍讀到第 1 則「你好」。
- **預期 Red**：外人回應包含「你好」。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-42 到期席發訊遭拒仍保存逾時

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期席發訊遭拒仍保存逾時的規則失效。
- **前置條件**：Fixture「HTTP 含一則訊息」；最後確認在線為 小華 T0+29s，小明 T0，推時鐘到 T0+30s。
- **輸入**：小明用新 K 送 messageText=回來了嗎。
- **觀測通道**：HTTP 回應、首讀 獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`、具原席者唯讀 GET；首讀前不另同步。
- **預期輸出**：403 RECONNECT_EXPIRED；保存 timeout、小華勝。
- **必須不變**：只持久化第 1 手第 1 欄，依重力原為第 1 列，原棋局識別保留。兩席最後確認時間不變；列表只有原第 1 則。
- **預期 Red**：仍為 in_progress 或新增訊息。
- **需求依據**：FR-010、FR-015

#### BE-43 在線席發訊同時保存逾時

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止在線席發訊同時保存逾時的規則失效。
- **前置條件**：Fixture「HTTP 含一則訊息」；最後確認在線為 小華 T0+29s，小明 T0，推時鐘到 T0+30s。
- **輸入**：小華用新 K 送 messageText=回來了嗎。
- **觀測通道**：HTTP 回應、首讀 獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`、具原席者唯讀 GET；首讀前不另同步。
- **預期輸出**：200；保存 timeout、小華勝；第 2 則為小華的「回來了嗎」。
- **必須不變**：只持久化第 1 手第 1 欄，依重力原為第 1 列，原棋局識別保留。兩席最後確認時間不變；第 1 則不變。
- **預期 Red**：成功寫訊息但仍 in_progress。
- **需求依據**：FR-010、FR-012、FR-015

#### BE-44 暫離席發訊不構成返回

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止暫離席發訊不構成返回的規則失效。
- **前置條件**：Fixture「HTTP 含一則訊息」；最後確認在線為 小華 T0+10s，小明 T0，推時鐘到 T0+30s。
- **輸入**：小華用新 K 送 messageText=回來了嗎。
- **觀測通道**：HTTP 回應、首讀 獨立連線 `OnlineRoomStore.savedGame(roomId)` 與 `members(roomId)`、具原席者唯讀 GET；首讀前不另同步。
- **預期輸出**：200；第 2 則為小華的「回來了嗎」；仍 in_progress、無勝方。
- **必須不變**：只持久化第 1 手第 1 欄，依重力原為第 1 列，原棋局識別保留。兩席最後確認時間不變；第 1 則不變。
- **預期 Red**：小華 lastSeenAt 被刷新並獲勝。
- **需求依據**：FR-010、FR-012、FR-015

#### FE-09 雙頁按同順序讀原字串及重整結果

- **類型**：Acceptance Journey
- **介面／seam**：F4／房內聊天、原分頁重整
- **意圖**：防止雙頁按同順序讀原字串及重整結果的規則失效。
- **前置條件**：Fixture「瀏覽器一手局」，小美有獨立頁面。
- **輸入**：
  1. 小明送「你好」，確認後由小華傳「<b>將軍</b>」。
  2. 小明在原分頁重整。
  3. 小美僅持房碼查看該房聊天室。
- **觀測通道**：雙頁列表、純文字呈現、盤面與回合；小美頁面。
- **預期輸出**：
  1. 兩頁先見小明「你好」再見小華「<b>將軍</b>」，標記符號完整可見。
  2. 重整後同席，列表位置、發訊者與字串均保留。
  3. 小美看見 0 則該房訊息。
- **必須不變**：聊天室操作前的第 1 手與小華回合均保留。
- **預期 Red**：標記被渲染成粗體或重整重新排序。
- **需求依據**：FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-3

#### FE-10 聊天表單呈現可理解錯誤

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入
- **意圖**：防止聊天表單呈現可理解錯誤的規則失效。
- **前置條件**：Fixture「瀏覽器一手局」
- **輸入**：在獨立兩組房輸入兩個空格與 101 個「好」。
- **觀測通道**：輸入區錯誤提示、訊息清單與草稿
- **預期輸出**：分別顯示「請輸入訊息」與「訊息最多 100 字」。
- **必須不變**：原清單與草稿不變。
- **預期 Red**：錯誤提示未顯示且無效文字出現在清單。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 對手在落子確認後 2 秒內看到新棋與回合 | TDD Slice | FE-06 | 規格明訂單次延遲上限，無比例門檻 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、FE-01 |
| FR-002 | US1 | DB-02、BE-02、BE-03、BE-06 |
| FR-003 | US1 | DB-03、BE-05、FE-01 |
| FR-004 | US1 | DB-04、BE-07、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-04、BE-07、BE-08、BE-09、BE-10、BE-11、BE-12、BE-20、DB-08 |
| FR-006 | US1 | BE-14、BE-15、BE-16、BE-17、BE-18、BE-19、FE-01 |
| FR-007 | US1 | DB-05、BE-06 |
| FR-008 | US2 | BE-21、FE-08 |
| FR-009 | US2 | DB-06、BE-22、BE-23、FE-07 |
| FR-010 | US2、US3 | DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、FE-07、BE-42、BE-43、BE-44 |
| FR-011 | US2 | DB-06、BE-35、BE-36、FE-07 |
| FR-012 | US3 | DB-20、BE-37、BE-43、BE-44、FE-09 |
| FR-013 | US3 | BE-37、BE-38、BE-39、BE-40、BE-41、FE-09、FE-10 |
| FR-014 | US3 | BE-37、FE-09 |
| FR-015 | US1、US2、US3 | DB-01、DB-03、DB-04、BE-07、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、BE-21、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、FE-07、DB-20、BE-37、BE-42、BE-43、BE-44、FE-09 |
| FR-016 | US1、US2、US3 | DB-01、DB-02、DB-03、DB-04、DB-05、BE-04、BE-05、BE-13、BE-20、BE-21、BE-34、BE-36、DB-20、BE-37 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-06 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-06 |
| SC-003 | US1 | DB-04 |
| SC-004 | US3 | FE-09 |
| SC-005 | US3 | BE-37、BE-41、FE-09 |
| US1-1 | US1 | BE-01、FE-01 |
| US1-2 | US1 | DB-02、BE-02、BE-03、BE-06 |
| US1-3 | US1 | DB-03、BE-05、FE-01 |
| US1-4 | US1 | DB-04、BE-07、FE-01、FE-02、FE-06 |
| US1-5 | US1 | BE-08、BE-09、BE-10、BE-11、BE-12、BE-20 |
| US1-6 | US1 | BE-14、BE-15、BE-16、BE-17、BE-18、BE-19、FE-01 |
| US1-7 | US1 | DB-05、BE-06 |
| US1-8 | US1 | FE-03、FE-04、FE-05 |
| US2-1 | US2 | BE-21、FE-08 |
| US2-2 | US2 | BE-22、BE-23、FE-07 |
| US2-3 | US2 | DB-06、BE-35、BE-36、FE-07 |
| US2-4 | US2 | DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、FE-07 |
| US3-1 | US3 | BE-37、FE-09 |
| US3-2 | US3 | BE-38、BE-39、BE-40、BE-41、FE-10 |
| US3-3 | US3 | FE-09 |

- 只有後端驗證的權限、非法輸入、提交與併發結果，由公開 HTTP 或 MySQL 直接觀測，瀏覽器自己會擋住部分無效請求且不能直接證明提交來源。
- FR-017、FR-018、NFR-001、SC-001、SC-002 的模式、視覺、同步時差或雙頁旅程由瀏覽器斷言，後端無可見介面。
- Acceptance Scenario 逐一列在表內 US 編號列；等待、裁定與離房辨識分案。


### 原始輸入核對

- Rule 1–3：逐列核對 plan.md 的 12 個介面、端點與單一組別；命令依 research.md §4。US1 房與棋步先於 US2 時間，US3 再使用該時間語意。公開讀取的 SELECT 與帶副作用的同步分開，沒有把具名宣告認定為已運行。
- Rule 4–5：以同一個會遮蔽錯誤的反例重查。落子早退、離房提前釋位、同步只改回傳等行為會使等情境的資料庫首讀失敗。POST 訊息尚無等價、經證實能隔離的候選；同一交易的寫入來源保留為限制。逾時資訊依 OpenAPI info，5／30 秒分支依 sync 描述及 data D3；未指定的返錯優先序避免使用多重錯誤輸入。重讀 data D4 的「不動棋步與結果」是指訊息變更本身，獨立期限裁定依合約 info。
- Rule 6：需求及編號驗收情境逐一映射；第一個過期後仍等待及第二個期限屆滿分別驗證。用 42 手預充棋盤時保留實際合法步序，未用直接修改資料建立終局。單次 2 秒門檻留在 FE-06。
- Rule 7–8：Fixtures 的公開建立步驟先於使用案例，測試資料重建、起始時間與固定先手列在環境。現有終局、時間與訊息以公開輸出或獨立唯讀首讀保護。未因框架或以內部欄位提供便利而更換業務觀測。

## 風險與未涵蓋

- 規劃來源只有設計及宣告摘錄。未實測應用接線、Docker、Clock 或真實 HTTP 排程。D4 獨立持久化寫入入口仍須實作。
- 實際人機選欄策略缺乏可核對的基準，只驗既有模式公開最低行為。錯誤提示未在 UI 或 API 定義原文者，只比較有來源的錯誤碼及可理解行為。
- HTTP 環境會啟用 online profile，排程能在命令或首讀前寫入。命令後同步也會補寫，故以唯讀儲存查詢作首讀，反向檢查仍須核對其他寫入來源。
- 定時失敗回滾的原則取自 plan.md B3。目前缺少已查證可在交易部分寫入後注入資料存取失敗的公開控制；後續讀到正確終局不能證明原交易回滾。跨房同收據鍵的失敗提交、原 HTTP 回應遺失與勝負競態的精確重疊時序也尚未單獨控制。現有收據重送、雙席並行及最終結果案例保護可直接觀測的部分。
- BE-42／BE-43 中可能由 HTTP profile 的定時評估提交終局；缺少可證明寫入者的排程控制或帶同等授權及交易的獨立訊息入口。只認列 HTTP 結果、個別持久結果與訊息保護。
