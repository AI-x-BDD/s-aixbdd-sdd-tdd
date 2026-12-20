# 四子棋線上雙人對戰｜首次完整測試規劃

規劃輸入：[規格](project/specs/001-connect-four-online/spec.md)、[介面與結構](project/specs/001-connect-four-online/plan.md)、[研究](project/specs/001-connect-four-online/research.md)、[技術堆疊](project/specs/001-connect-four-online/techstack.md)、[REST 合約](project/specs/001-connect-four-online/contracts/openapi.yaml)、[資料模型](project/specs/001-connect-four-online/data/data-model.dbml)、[UI 規劃](project/specs/001-connect-four-online/ui/plan.md)、[專案限制](project/reference/constraints.md)、[候選](candidates.md)、[選案](selected.md)。

## 測試範疇

涵蓋房間生命週期、行棋與終局、命令授權／重送／競爭、時間邊界、重整與重啟、聊天與既有模式入口。真資料庫層驗已確認交易、API 層驗 Bearer 與合約、前端層驗可見狀態和操作。

不納入對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管、歷史對局清單，依規格 Out of Scope。

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
|---|---|---|---|---|---|
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | UI §3.3 O1、O5，§4–5 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | UI §2、§3.3 O2、§3.4、§4–5 | US1 | 前端狀態 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | UI §3.3 O3、§4–5 | US2 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | UI §3.3 O4、§4–5 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | OpenAPI createRoom、joinRoom、markReady | US1 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | OpenAPI playMove、GameSnapshot | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | OpenAPI info、syncRoom、leaveRoom | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | OpenAPI sendMessage、listMessages | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | DBML d1_room_membership、收據鍵、交易 Note | US1～US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | DBML d2_game、online_moves 主鍵 | US1～US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | DBML d3_presence、last_seen_at | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | DBML d4_messages、同房序號鍵 | US3 | 後端 |

## 測試組

| 組 | 層級 | 指令（專案根） | 責任 |
|---|---|---|---|
| 後端 | 領域、Store／MySQL、真 HTTP | `mvn -f connect-four/backend/pom.xml -Ponline-tests verify` | JUnit 5、Spring Boot Test、Testcontainers MySQL；參考 POM 的 Failsafe profile |
| 前端狀態 | Vue 狀態協調 | `npm --prefix connect-four/frontend test` | Node test runner；F2 歸此組，雙頁旅程也透過 F2 觀測 |
| 瀏覽器 | 使用者操作、跨頁與本機延遲 | `npm --prefix connect-four/frontend run test:e2e` | Playwright Chromium、真後端；承載三趟旅程及 F2 可見驗證 |

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
|---|---|---|---|
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立准入、準備、棋局及雙頁的基線 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 重用具原憑證及已確認棋步的房間 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 重用房內身分、行棋及重整／重啟窗口 |

## 測試資料與環境

- **資料庫**：每個案例及參數列使用全新 MySQL 8.4 隔離資料庫，啟動時套用專案遷移；需要重啟的案例保留該次資料庫至兩次讀取完成。HTTP 與 Store 觀測使用同庫，Store 首讀透過新連線。慣例 A＝小明、B＝小華、X＝小美，各有獨立 Bearer。HTTP 身分使用分頁生成的憑證，Store 前置用各原憑證的 tokenHash；直接命令依公開簽章使用與操作輸入一致的 requestHash，同請求重送沿用，改內容時重算。UUID 輸入採合法值，第 n 個新操作用 `00000000-0000-4000-8000-` 加 12 位十進位 n；每案由 1 起算。房間／席位／棋局識別及真房碼均由建立的回傳取得；Store 提供識別值的前置使用獨立合法 UUID。無效房碼用新庫未用的 `MISS42`，不同棋局 UUID 用該庫從未配置的 `99999999-9999-4999-8999-999999999999`。
- **時間**：T0＝2026-12-13T00:00:00Z；一般後端案例固定 T0。Store 時效案例只連該資料庫，無 HTTP context、瀏覽器、其他執行者，時間透過公開 Instant／Clock；advance 本身沒有資料寫入。HTTP 期限案例使用研究 §4 的可注入業務 Clock，精確閾值照下列資料；參考工廠 HTTP 埠為動態，部署的隔離瀏覽器測試依 plan 使用 8194／5194。HTTP 排程可能依真實時間啟動，已保存狀態可取證，寫入者須依風險限縮。
- **先手**：預設 A 先手。C11 的第二組控制 B 先手，且交換準備順序另獨立跑。瀏覽器 AJ1 要求控制 A 先手，若接線尚未完成，等控制可用再跑。對需要 B 是下一手的個案，A 下欄 1 即可達；需要 A 是下一手的個案，A 下欄 1、B 下欄 2。
- **瀏覽器**：每位玩家獨立 Chromium BrowserContext，同一玩家的重整保留原頁身分。斷線測試只隔離指定頁面；指定期限前其餘頁只依案例要求同步。NFR 另用雙前景頁、已完成開局、無人工延遲、實際同步週期及單調計時。
- **競爭**：獨立請求使用共同起始屏障並等待全部完成才首讀。要證明先後時，收到第一操作結果後立即唯讀確認提交，再送第二操作。對並送資料只驗不變量。
- **符號與比對方式**：create＝POST /api/online/rooms，join＝POST /api/online/rooms/join；ready／moves／sync／leave／POST 或 GET messages＝/api/online/rooms/{roomId} 下同名路徑。小寫路由名沿用此對照。命令輸入以具名欄位給值；未寫操作鍵時使用下一個新 ID。相同／不變＝逐欄深比對基線；恰好＝計數及成員皆符；順序＝逐項比對；無快照／無訊息外洩＝整份回應沒有房間資料或清單內容；拒絕未指明碼者按契約查拒絕類別。棋盤頂至底比對，落點列 1 是底列；盤不變包含棋步／手數／落點，輪次不變僅用於結果不變的可行棋或等待情境，終局固定下一手及回合為 null。
- **時間矩陣**：X1＝A 最近 T0、B 最近 T0+26s、動作 T0+30s（A 到期／B 在線）；X2＝A 最近 T0、B 最近 T0+24s、動作 T0+30s（A 到期／B 暫離且仍有資格）；X3＝兩席最近 T0、動作 T0+30s（兩席到期），另用 B 最近 T0+2s、動作 T0+32s 驗先後到期。X1／X2 從基線在所列時間僅由 B 同步一次，其他時間無受測房寫入；HTTP 若有排程，受影響的歸因受限。

### Fixtures

| 名稱 | 內容與建立方式 | 最早可用 |
|---|---|---|
| Store 雙席房 | `registerRoom` 建 K7M4PX／小明；`joinRoom` 以原碼加入小華，使用各自的 tokenHash 與新操作鍵，T0 | US1 D02 之後 |
| Store 原局 | Store 雙席房各以 `ready` 準備，A 先手，取 `savedGame` 的識別 | US1 D03 之後 |
| Store 一手／二手局 | Store 原局，以 `play` 由 A 下第 1 手欄 1；二手局再由 B 下第 2 手欄 2 | US1 D04 之後 |
| HTTP 空席房 | A 用 create、nickname=小明，取 room.id、code、會員 ID | US1 C02 之後 |
| HTTP 雙席房 | HTTP 空席房由 B 用 join、nickname=小華及所取 code | US1 C07 之後 |
| HTTP 原局 | HTTP 雙席房 A、B 各送 ready 取同一 game.id，A 先手 | US1 C11 之後 |
| HTTP 一手／二手局 | HTTP 原局依序送 A 欄 1；二手局再送 B 欄 2，turnNumber 分別為 1、2 | US1 C14 之後 |
| HTTP 直連四 | HTTP 原局 A、B 依次下 1,2,1,2,1,2,1；六手版本省略最後一手 | US1 C19 之後 |
| Store／HTTP 時限局 | 各自取一手或二手局，按時間矩陣只進行指定同步。時間案例標明角色與所選前置 | Store 在 US2 S00、HTTP 在 US2 H00 之後 |
| 兩頁房間 | 兩頁選「線上雙人」，A 輸入「小明」點「建立房間」，B 輸入「小華」與 A 當前房碼點「加入房間」；各點「準備」，需一手時 A 選第 1 欄 | US1 AJ1 之後 |
| 房內一則 | HTTP 一手局，A 送 messageText=「先手」並取得收據 | US3 C66 之後 |

## 測試案例

每列參數在新環境獨立執行。案例若要求比較原狀，於輸入前凍結可讀基線，執行後在任何可能另寫的同步、排程或命令前做計畫內的首讀。固定 T0 的案例不會因時間推進裁定。競爭案例用兩個請求回應與保存值判定。

## US1 與朋友從建房玩到終局

### Seams

| 公開入口 | 介面 | 能抓到 | 抓不到 |
|---|---|---|---|
| Store.registerRoom／joinRoom／ready／play、members／savedGame／moves | D1、D2 | 席位、棋步、收據重播與提交後的資料，唯讀避免同步修復 | Bearer 接線和使用者畫面 |
| create、join、ready、moves、sync、leave | B1、B2、B3 | 准入、授權、勝負、回傳與重送；Store 首讀可辨識 API 只改回應 | 網頁渲染；時鐘前進後排程可能另寫 |
| OnlineRoom 的公開 play／snapshot | B2 | 棋規、重力、不同方向與第 42 手 | 交易和 HTTP 授權 |
| 房間表單、棋盤、結果及模式選單；前端公開狀態協調邊界（待建） | F1、F2 | 操作、狀態版本及可見同步 | 交易歸因 |

#### D01 登記後可讀首席（C01）

- **類型**：TDD Slice
- **介面／seam**：D1／Store.registerRoom、members
- **意圖**：防止登記收據有席位但資料庫未保存首席。
- **前置條件**：環境「資料庫」「時間」，空庫。
- **輸入**：T0 登記房碼 K7M4PX、暱稱小明、A 雜湊、鍵 1。
- **觀測通道**：Admission；另一連線 members(roomId)。
- **預期輸出**：會員 ID 等於 Admission 的 memberId，只有小明一席、ready=false、lastSeenAt=T0。
- **必須不變**：無，操作前無房間。
- **預期 Red**：回傳會員 ID，但 members 為空。
- **需求依據**：FR-001、FR-015

#### D02 加入保存第二席（C03）

- **類型**：TDD Slice
- **介面／seam**：D1／Store.joinRoom、members
- **意圖**：防止加入返回成功卻沒有保存補位。
- **前置條件**：環境「資料庫」「時間」，照 D01 建房。
- **輸入**：T0 以 B 雜湊、鍵 2、暱稱小華與 K7M4PX 呼叫 joinRoom。
- **觀測通道**：Admission；members。
- **預期輸出**：同房恰有 A、B 兩席且不同色，B ID 等於加入結果。
- **必須不變**：A 席位與暱稱。
- **預期 Red**：回傳 B 成功但只讀到 A。
- **需求依據**：FR-001、FR-015

#### D03 準備原子開一局（C10、C11）

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store.ready、members、savedGame
- **意圖**：防止兩個準備提交後沒有保存唯一一局。
- **前置條件**：Store 雙席房，T0。
- **輸入**：A 鍵 3、B 鍵 4；每次使用各席雜湊，先 A 等回應再 B；另列同時提交，先手分別固定 A／B。
- **觀測通道**：依次組首個回應後 members／savedGame，再看第二結果；並送組待兩回應後首讀。
- **預期輸出**：依次組首後恰一 ready、無棋局；兩次完成後雙席都 ready、恰一 savedGame、無棋步、先手為指定席。
- **必須不變**：雙席 ID 及顏色。
- **預期 Red**：兩席都 ready 但重開連線查無棋局。
- **需求依據**：FR-003、FR-015、US1-3

#### D04 落子保存一筆棋步（C14）

- **類型**：TDD Slice
- **介面／seam**：D2／Store.play、moves、savedGame
- **意圖**：防止落子成功只改回應。
- **前置條件**：Store 原局，T0。
- **輸入**：A 用自己的雜湊、鍵 5、原 gameId、turn=1、column=1；B 再用鍵 6、turn=2、column=2。
- **觀測通道**：每個回應後用新連線 moves 和 savedGame。
- **預期輸出**：依次讀到 [(1,1)]、[(1,1),(2,2)]。
- **必須不變**：原 gameId、firstMemberId、in_progress、無勝者。
- **預期 Red**：第一手有回傳棋步，moves 仍為空。
- **需求依據**：FR-005、FR-015

#### C02 建房重播不換席

- **類型**：TDD Slice
- **介面／seam**：B1／create
- **意圖**：防止同一建房重送產生另一房。
- **前置條件**：環境「資料庫」「時間」，空庫。
- **輸入**：A 送 nickname=小明、鍵 1，留存首次成功回應並模擬呼叫方遺失；再送相同請求。
- **觀測通道**：兩次回應及 members。
- **預期輸出**：兩次 201，receipt 深相等，room.id、code、youMemberId 相同；首房有 A。
- **必須不變**：首次房及席仍可讀。
- **預期 Red**：第二次 201 帶另一個房 ID。
- **需求依據**：FR-001、FR-016

#### C07 同入房同時送

- **類型**：TDD Slice
- **介面／seam**：B1、D1／join、members
- **意圖**：防止相同入房產生重複會員。
- **前置條件**：HTTP 空席房。
- **輸入**：B 同時送兩次 nickname=小華、code=原碼、鍵 2。
- **觀測通道**：兩個回應及 members 首讀。
- **預期輸出**：兩次 201、收據和 B 會員 ID 相同，恰兩席。
- **必須不變**：A 席。
- **預期 Red**：一個 201、一個 ROOM_FULL。
- **需求依據**：FR-001、FR-016、US1-1

#### C04 第三人不能加入滿房

- **類型**：TDD Slice
- **介面／seam**：B1、D1／join、members
- **意圖**：防止滿房加入第三席。
- **前置條件**：HTTP 雙席房。
- **輸入**：X 送 nickname=小美、code=原碼、鍵 10。
- **觀測通道**：HTTP、members。
- **預期輸出**：409 ROOM_FULL。
- **必須不變**：A、B 席及準備狀態。
- **預期 Red**：201，席位被替換。
- **需求依據**：FR-002、US1-2

#### C06 兩人爭最後一席

- **類型**：TDD Slice
- **介面／seam**：B1、D1／join、members
- **意圖**：防止同一空席被重複分配。
- **前置條件**：HTTP 空席房。
- **輸入**：B 與 X 用各自 Bearer、暱稱小華與小美、原碼、鍵 10／11 並送。
- **觀測通道**：兩個回應；members。
- **預期輸出**：一個 201、一個 409 ROOM_FULL；新增席等於成功結果。
- **必須不變**：A 的席與身分。
- **預期 Red**：兩個 201。
- **需求依據**：FR-002、FR-016

#### C10 第一席準備仍等候

- **類型**：TDD Slice
- **介面／seam**：B1／ready
- **意圖**：防止只有第一席準備便開局。
- **前置條件**：HTTP 雙席房。
- **輸入**：A 用鍵 10 準備。
- **觀測通道**：HTTP room、savedGame。
- **預期輸出**：200、waiting、A.ready=true、game=null。
- **必須不變**：B.ready=false，成員不換。
- **預期 Red**：一人準備後 room.game 已有 ID。
- **需求依據**：FR-003、US1-3

#### C11 雙席準備得到同一空盤

- **類型**：TDD Slice
- **介面／seam**：B1／ready
- **意圖**：防止雙席準備後各看到不同局。
- **前置條件**：HTTP 雙席房；控制先手 A，另用 B 先手跑一次。
- **輸入**：A、B 用鍵 10、11 準備；令雙請求交疊。兩個請求完成後先讀 savedGame，再讓兩人各用新鍵取得當前局。
- **觀測通道**：回應中的當前 room 和新連線 savedGame。
- **預期輸出**：兩人的當前 room 是同一 game.id、6×7 全 null、moveCount=0、turnNumber=1、firstMemberId=currentMemberId=指定先手。
- **必須不變**：原雙席。
- **預期 Red**：兩邊讀到不同 game.id。
- **需求依據**：FR-003、US1-3

#### C12a 原準備請求重播

- **類型**：TDD Slice
- **介面／seam**：B1／ready
- **意圖**：防止成功準備的重送回不同收據。
- **前置條件**：HTTP 雙席房，A 鍵 10 先準備，B 鍵 11 開局。
- **輸入**：A 再送鍵 10。
- **觀測通道**：操作回應及 savedGame。
- **預期輸出**：200、receipt 等於 A 鍵 10 首次收據。
- **必須不變**：目前棋局 ID、棋步及先手。
- **預期 Red**：重送回內容不同的收據。
- **需求依據**：FR-003、FR-016、US1-3

#### C12b 開局後新準備維持同一局

- **類型**：TDD Slice
- **介面／seam**：B1／ready
- **意圖**：防止後續新準備重置棋局。
- **前置條件**：HTTP 原局。
- **輸入**：B 以新鍵 20 準備。
- **觀測通道**：回應如帶 room 取 game.id；savedGame 首讀。
- **預期輸出**：仍只有原棋局。
- **必須不變**：原先手、棋步。
- **預期 Red**：savedGame 換成另一 ID。
- **需求依據**：FR-003、US1-3

#### C13 房外不能準備

- **類型**：TDD Slice
- **介面／seam**：B1、D1、D2／ready、members、savedGame
- **意圖**：防止房外成員改動準備。
- **前置條件**：HTTP 雙席房。
- **輸入**：X 以自身 Bearer、鍵 20、目標原房準備。
- **觀測通道**：回應、members、savedGame。
- **預期輸出**：403 ROOM_FORBIDDEN，無快照。
- **必須不變**：兩席及各 ready=false、無棋局。
- **預期 Red**：403 但 A 變成已準備。
- **需求依據**：FR-016

#### C14 合法落子回最低空格及下一手

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止確認的落子未正確套用重力與輪替。
- **前置條件**：HTTP 原局。
- **輸入**：A 第 1 手、B 第 2 手均送原 gameId、columnNumber=1，各用新鍵。
- **觀測通道**：兩次 room、receipt.move，及兩次 moves 首讀。
- **預期輸出**：第 1 手為 (1,1,1,red)，turnNumber=2 且 B 當前；第 2 手為 (2,1,2,yellow)，turnNumber=3 且 A 當前；盤與 moves 對應。
- **必須不變**：原棋局與先手；第二手後原紅棋仍在底列。
- **預期 Red**：第二棋出現在底列，覆蓋原紅棋。
- **需求依據**：FR-004、FR-005、US1-4

#### C15 原席錯人落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止非當前席插手。
- **前置條件**：HTTP 原局，A 當前。
- **輸入**：B 送原 gameId、turnNumber=1、columnNumber=1。
- **觀測通道**：回應及 savedGame 首讀。
- **預期輸出**：409 WRONG_TURN。
- **必須不變**：原空盤、無棋步及 in_progress。
- **預期 Red**：200 且 B 有第一步。
- **需求依據**：FR-005、US1-5

#### C16 舊手數或錯棋局識別

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止過時命令推進已確認棋局。
- **前置條件**：HTTP 一手局，B 當前。
- **輸入**：B 用欄 2；獨立跑原 gameId+手數 1、未配置 gameId+手數 2。
- **觀測通道**：回應及 savedGame。
- **預期輸出**：409 STALE_TURN。
- **必須不變**：原 1 手及 in_progress。
- **預期 Red**：200、新增 B 的第 2 手。
- **需求依據**：FR-005、US1-5

#### C17 已滿欄拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止第七顆棋落入已滿欄。
- **前置條件**：HTTP 原局依序在欄 3 交替下 6 手。
- **輸入**：A 送原 gameId、turnNumber=7、columnNumber=3。
- **觀測通道**：回應及 savedGame。
- **預期輸出**：409 COLUMN_FULL。
- **必須不變**：原狀 6 手及 in_progress。
- **預期 Red**：200 且棋步是第 7 筆。
- **需求依據**：FR-005、US1-5

#### C18 欄 0 與 8 越界

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止接受盤外落點。
- **前置條件**：HTTP 原局。
- **輸入**：A 送原 gameId、turnNumber=1；columnNumber 分別 0、8。
- **觀測通道**：回應及 savedGame。
- **預期輸出**：400 INVALID_COLUMN。
- **必須不變**：空盤與 in_progress。
- **預期 Red**：200 接受欄 8。
- **需求依據**：FR-005、US1-5

#### C19 終局後拒絕新手

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止終局後新增合法形狀的棋步。
- **前置條件**：HTTP 原局，A、B 交替 1,2,1,2,1,2,1；確認 A 連四。
- **輸入**：B 以新鍵送原 gameId、turnNumber=8、columnNumber=2。
- **觀測通道**：第 7 手 room、拒絕回應及 savedGame。
- **預期輸出**：第 7 手 finished、connect_four、勝者 A、無下一手；新手 409 GAME_FINISHED。
- **必須不變**：7 手和原勝者。
- **預期 Red**：200 且第 8 手存在。
- **需求依據**：FR-005、FR-006、US1-5、US1-6

#### C20 房外不能落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止知道棋局資料的房外訪客落子。
- **前置條件**：HTTP 原局。
- **輸入**：X 用原 gameId、turnNumber=1、columnNumber=1、自身 Bearer。
- **觀測通道**：回應及 savedGame。
- **預期輸出**：403 ROOM_FORBIDDEN。
- **必須不變**：空盤和 in_progress。
- **預期 Red**：200 且有一手。
- **需求依據**：FR-016

#### C21 同手重送只提交一次（含 C23 重送）

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止相同落子二次生效。
- **前置條件**：HTTP 原局；終局列用 HTTP 直連四的六手版本。
- **輸入**：A 送欄 1，原 gameId、鍵 30、turnNumber=1 或六手列的 7；兩次並送，另跑首次確認但回應遺失後再送。
- **觀測通道**：兩次 HTTP、保存棋步與當時的 room 回合。
- **預期輸出**：兩次 200、收據一致；第一手列只多一步且只換到 B 的第 2 手；第 7 手列恰 7 手、A connect_four。
- **必須不變**：已確認的前置棋步。
- **預期 Red**：兩成功收據不同，或盤多兩步。
- **需求依據**：FR-006、FR-016、SC-003

#### C22 不同鍵爭同一手

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止同一回合用不同操作鍵確認兩次。
- **前置條件**：HTTP 原局。
- **輸入**：A 同送兩請求，原 gameId、手數 1，鍵 31／32、欄 1／2。
- **觀測通道**：兩回應及 savedGame。
- **預期輸出**：恰一確認，恰一筆棋步，欄等於成功收據。
- **必須不變**：遊戲 ID、A 為先手。
- **預期 Red**：兩個成功收據確認同一回合。
- **需求依據**：FR-005、FR-016

#### C24 未開局不得落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止等候房因落子自行開局。
- **前置條件**：HTTP 雙席房。
- **輸入**：A 送未配置 gameId、turnNumber=1、columnNumber=1。
- **觀測通道**：回應及 savedGame。
- **預期輸出**：409 GAME_UNAVAILABLE。
- **必須不變**：無棋局、原雙席。
- **預期 Red**：200 且建立一局。
- **需求依據**：FR-005

#### C25 直連四棋規

- **類型**：TDD Slice
- **介面／seam**：B2／OnlineRoom.play、snapshot
- **意圖**：防止漏判垂直四連。
- **前置條件**：環境「資料庫」「先手」，公開建構 OnlineRoom，A 紅先手、B 黃，空欄序。
- **輸入**：A／B 輪流以手數 1–7 落欄 1,2,1,2,1,2,1。
- **觀測通道**：每手 snapshot。
- **預期輸出**：前 6 手 in_progress，第 7 手 connect_four，A 勝且下一手為空。
- **必須不變**：前 6 顆位置。
- **預期 Red**：第 7 手仍 in_progress。
- **需求依據**：FR-006、US1-6

#### C26 橫連四棋規

- **類型**：TDD Slice
- **介面／seam**：B2／OnlineRoom.play、snapshot
- **意圖**：防止漏判底列橫四連。
- **前置條件**：環境「先手」，照 C25 公開建構空盤。
- **輸入**：A／B 落欄 1,1,2,2,3,3,4。
- **觀測通道**：每手 snapshot。
- **預期輸出**：前 6 手 in_progress；第 7 手 A 底列 1–4、connect_four。
- **必須不變**：前 6 顆位置。
- **預期 Red**：第 7 手仍 in_progress。
- **需求依據**：FR-006

#### C27 兩個斜向連四

- **類型**：TDD Slice
- **介面／seam**：B2／OnlineRoom.play、snapshot
- **意圖**：防止斜向只判一種方向。
- **前置條件**：環境「先手」，照 C25 公開建構空盤。
- **輸入**：A／B 輪流各跑 5,4,4,6,3,6,5,6,5,1,6 及 2,1,4,3,5,3,3,2,4,2,2。
- **觀測通道**：每手 snapshot。
- **預期輸出**：前 10 手 in_progress；兩列分別走到第 11 手斜向 connect_four，A 勝。
- **必須不變**：前 10 顆位置。
- **預期 Red**：一列第 11 手仍 in_progress。
- **需求依據**：FR-006

#### C28 滿盤無四連判和

- **類型**：TDD Slice
- **介面／seam**：B2／OnlineRoom.play、snapshot
- **意圖**：防止棋盤填滿仍維持進行。
- **前置條件**：環境「先手」，照 C25 公開建構空盤。
- **輸入**：A／B 輪流下 2,7,2,3,2,2,1,4,3,4,4,6,5,6,4,4,7,1,5,6,7,3,7,4,1,3,6,2,5,6,3,7,1,6,7,5,5,2,3,5,1,1。
- **觀測通道**：每手 snapshot。
- **預期輸出**：前 41 手 in_progress；第 42 手 draw、無勝者及下一手、盤滿。
- **必須不變**：前 41 顆位置。
- **預期 Red**：第 42 手仍 in_progress。
- **需求依據**：FR-006

#### C29 滿盤連四優先

- **類型**：TDD Slice
- **介面／seam**：B2／OnlineRoom.play、snapshot
- **意圖**：防止第 42 手的連四被滿盤和局覆蓋。
- **前置條件**：環境「先手」，照 C25 公開建構空盤。
- **輸入**：A／B 輪流下 6,3,6,1,5,2,4,4,1,3,1,1,1,4,3,5,1,5,3,6,5,5,2,2,3,4,4,7,2,5,7,2,2,3,7,4,6,7,7,7,6,6。
- **觀測通道**：每手 snapshot。
- **預期輸出**：前 41 手 in_progress；第 42 手 connect_four、B 勝、盤滿。
- **必須不變**：前 41 顆位置。
- **預期 Red**：第 42 手 draw。
- **需求依據**：FR-006

#### C33 等候局釋位及清準備

- **類型**：TDD Slice
- **介面／seam**：B3、D1／leave、members、join
- **意圖**：防止等候時離席後仍留有舊準備。
- **前置條件**：HTTP 雙席房，A 用 ready，B 未準備。
- **輸入**：B 用新鍵離開；首讀後 X 以 code、nickname=小美 加入。
- **觀測通道**：leave 回應、members 首讀、join 回應。
- **預期輸出**：200 後只有 A 且 ready=false；X 201 並填 B 原席。
- **必須不變**：A 的 ID、顏色。
- **預期 Red**：B 離開成功但 A.ready=true。
- **需求依據**：FR-007、US1-7

#### C34 最後一席離開關房

- **類型**：TDD Slice
- **介面／seam**：B3、B1／leave、join
- **意圖**：防止無成員房碼仍然可用。
- **前置條件**：HTTP 空席房。
- **輸入**：A 離開，X 用舊碼與暱稱小美加入。
- **觀測通道**：兩回應及 members。
- **預期輸出**：leave 200、原房無有效席、join 404 ROOM_NOT_FOUND。
- **必須不變**：無；閉房會移除最後有效席，拒絕回應不提供原房狀態。
- **預期 Red**：X 得 201。
- **需求依據**：FR-002、FR-007、US1-7

#### C05 無效房碼拒絕

- **類型**：TDD Slice
- **介面／seam**：B1／join
- **意圖**：防止不存在或已關房碼可入房。
- **前置條件**：環境「資料庫」使用 MISS42；另用 C34 的關房碼。
- **輸入**：X 送 nickname=小美、各自的無效 code、新鍵。
- **觀測通道**：HTTP 回應。
- **預期輸出**：404 ROOM_NOT_FOUND，整份回應無房間快照。
- **必須不變**：無；沒有可變更的有效目標席。
- **預期 Red**：201 或回傳可用房。
- **需求依據**：FR-002、US1-2

#### C35 離席重播不移除補位者

- **類型**：TDD Slice
- **介面／seam**：B3、D1／leave、members
- **意圖**：防止 B 的舊離開請求刪除後來補位的 X。
- **前置條件**：按 C33，B 使用鍵 36 離房且 X 已補位。
- **輸入**：B 重送原房原鍵 36。
- **觀測通道**：leave 回應及 members。
- **預期輸出**：200、同原收據、room=null。
- **必須不變**：A、X 仍在同席。
- **預期 Red**：回相同收據但 X 消失。
- **需求依據**：FR-007、FR-016

#### C09 房碼不能接管活動或終局原席

- **類型**：TDD Slice
- **介面／seam**：B1、D1／join、members
- **意圖**：防止房碼讓第三人取代原席。
- **前置條件**：HTTP 原局、HTTP 直連四各跑一次；暫停列留 US2 H02。
- **輸入**：X 用原碼、暱稱小美、新鍵加入。
- **觀測通道**：HTTP、members。
- **預期輸出**：409 ROOM_UNAVAILABLE。
- **必須不變**：A、B 的 ID 和席位。
- **預期 Red**：201 且 X 占據任一原席。
- **需求依據**：FR-011、FR-016

#### C08 同鍵不同請求拒絕

- **類型**：TDD Slice
- **介面／seam**：B1、B2、D1／join、ready、moves、members、savedGame
- **意圖**：防止重用操作鍵執行第二個請求。
- **前置條件**：兩個房間各有 A 及另一合法席，兩房皆 A 先手；A 在第一房以鍵 39 完成第 1 手；另用等候雙席房準備作為動作差異列。
- **輸入**：同鍵改欄 1→2、改目標到第 2 房並傳該局 ID、或用已成功 join 的鍵改送該成員在等候房的 ready。
- **觀測通道**：HTTP、兩房 savedGame／members 首讀。
- **預期輸出**：409 OPERATION_CONFLICT，兩房及等候房皆沒有第二個命令效果。
- **必須不變**：已確認棋步、目標房空盤或等候房 ready。
- **預期 Red**：同鍵改目標仍 200 且另一房多一手。
- **需求依據**：FR-016

#### C78 跨房同鍵競爭只提交一房

- **類型**：TDD Slice
- **介面／seam**：B2、D1、D2／moves、savedGame
- **意圖**：防止跨房並送讓相同鍵提交兩次。
- **前置條件**：依 C08 建兩房，A 在兩房都可落第 1 手。
- **輸入**：A 同用鍵 40 並送，兩目標各帶正確 gameId、手數 1，欄分別 1、2。
- **觀測通道**：兩回應及兩房各自的 savedGame。
- **預期輸出**：恰一 200，另一 409 OPERATION_CONFLICT；只有成功房一手。
- **必須不變**：兩房 ID、原席與先手。
- **預期 Red**：敗方 409 但該房也保存棋步。
- **需求依據**：FR-016

#### C23 終局手與認輸只有首次裁定

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／moves、leave、savedGame
- **意圖**：防止第二個合法發起的命令覆寫先提交的終局。
- **前置條件**：HTTP 直連四六手版，A 當前，B 仍具資格。
- **輸入**：A 送合法第 7 手欄 1；B 送新鍵 leave。各跑 A 完成並首讀後再 B，以及 B 完成並首讀後再 A；另並送一列。
- **觀測通道**：每個已知提交後先 savedGame，最後讀同一局。
- **預期輸出**：A 先是 A connect_four、7 手；B 先是 A resignation、6 手、A 的新落子 GAME_FINISHED；並送只允許兩個一致結果之一。
- **必須不變**：首次已保存的裁定與棋步。
- **預期 Red**：第一次 read 是 connect_four，最後變成 resignation。
- **需求依據**：FR-006、FR-008、FR-016


#### AJ1 從建房到七手直連四（C01、C03、C25、C30）

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2、B1、B2、B3／雙頁房間和棋盤
- **意圖**：防止兩位朋友無法在各自頁面完成同一局。
- **前置條件**：環境「瀏覽器」「先手」「資料庫」，A 先手。
- **輸入**：
  1. A 選「線上雙人」，輸入「小明」，點「建立房間」。
  2. B 選「線上雙人」，輸入「小華」及 A 畫面房碼，點「加入房間」。
  3. A、B 各點「準備」。
  4. 兩頁輪流落欄 1,2,1,2,1,2，每步等雙頁反映該手後繼續。
  5. A 點第 1 欄下第 7 手。
- **觀測通道**：雙頁的房碼、席位、棋盤、已確認手數、回合提示和欄按鈕。
- **預期輸出**：
  1. A 看到系統房碼和「等待朋友加入」。
  2. 雙頁同碼，顯示小明紅席、小華黃席。
  3. 雙頁同一個 6×7 空盤；A 顯示「輪到你了」，B 顯示「等待對手落子」，僅 A 欄位可按。
  4. 每手後雙頁同盤、手數 1 至 6 相符；可落子控制只切換到下一席。
  5. 雙頁同一 7 手盤，欄 1 由底往上四顆紅棋，均顯示「小明獲勝」且各欄停用。
- **必須不變**：兩頁原房碼與原席位。
- **預期 Red**：第 7 手 A 顯示小明獲勝，B 仍顯示輪到自己且欄可按。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6。

#### C31 晚到快照保留當前狀態

- **類型**：TDD Slice
- **介面／seam**：F2／公開狀態協調邊界，待建
- **意圖**：防止晚到回應回退棋盤和操作權。
- **前置條件**：環境「瀏覽器」「先手」；以目前房兩手及他房快照構造合約值。
- **輸入**：先送本房 revision=9、2 手、當前 A；接續送本房 revision=8、1 手、當前 B；另列舊房 revision=10、1 手。
- **觀測通道**：公開可見棋盤、手數、當前席和按鈕可用性。
- **預期輸出**：仍保留本房 2 手、A 可操作，兩種舊回應都忽略。
- **必須不變**：本房 ID、revision=9、兩落點。
- **預期 Red**：第二個回應套用後手數降為 1。
- **需求依據**：FR-004、US1-4

#### C32 對手兩秒內看到手與回合

- **類型**：TDD Slice
- **介面／seam**：F2、B3／雙頁真實同步
- **意圖**：防止合法一手確認後對手逾兩秒才可行棋。
- **前置條件**：兩頁房間，環境「瀏覽器」本機雙前景，無額外延遲。
- **輸入**：A 點第 1 欄；從 A 的 HTTP 確認成功記事件單調時間，直到 B 頁同時顯示該手與輪到 B。
- **觀測通道**：同一計時基準的成功回應及 B 畫面事件。
- **預期輸出**：一個樣本，差值 ≤2000ms；B 的底列欄 1 是紅棋，手數 1 且 B 欄控制可用。
- **必須不變**：A、B 的原席。
- **預期 Red**：B 的棋步及新回合到 2001ms 才同時出現。
- **需求依據**：NFR-001、SC-002、US1-4

#### C74 保留同機雙人輪替

- **類型**：TDD Slice
- **介面／seam**：F1、F2／模式選單、棋盤
- **意圖**：防止新增線上模式後同機棋盤無法換手。
- **前置條件**：環境「瀏覽器」，首頁。
- **輸入**：點「同機雙人」，依序選欄 1、2。
- **觀測通道**：可見棋盤和文字座位／回合。
- **預期輸出**：底列欄 1 紅、欄 2 黃，兩手後輪到紅。
- **必須不變**：第一顆紅棋的位置。
- **預期 Red**：第二顆仍是紅，或輪替文字未更新。
- **需求依據**：FR-017、US1-8

#### C75 保留人機應手

- **類型**：TDD Slice
- **介面／seam**：F1、F2／模式選單、棋盤
- **意圖**：防止新增線上模式後電腦不再應手。
- **前置條件**：環境「瀏覽器」，首頁。
- **輸入**：點「人機對戰」，玩家點欄 1。
- **觀測通道**：玩家座位、電腦回合期間欄按鈕、之後棋盤及回合。
- **預期輸出**：玩家落點存在，電腦走棋期間不能再出手，之後多且只多一顆電腦棋並交回回合。
- **必須不變**：玩家第一顆棋。
- **預期 Red**：電腦回合仍可送出人類第二手。
- **需求依據**：FR-017、US1-8

#### C76 保留線上桌遊配色和字體

- **類型**：TDD Slice
- **介面／seam**：F1、F2／等候房及棋盤
- **意圖**：防止線上模式缺少指定棋色與系統字體。
- **前置條件**：兩頁房間；等候房畫面於準備前記錄。
- **輸入**：觀察等候畫面；開局後 A 欄 1、B 欄 2。
- **觀測通道**：實際畫面樣式和可辨認的席位文字。
- **預期輸出**：背景 #0B1630、面板／棋盤 #15294B、紅 #F76472、黃 #FFD15C；字體採 system-ui, -apple-system, BlinkMacSystemFont, sans-serif，雙席有文字名稱。
- **必須不變**：無；加入、準備及兩手會改變畫面。
- **預期 Red**：線上棋子套成相同顏色。
- **需求依據**：FR-018、US1-8


#### C05F 無效房碼與房滿顯示原因（C04、C05）

- **類型**：TDD Slice
- **介面／seam**：F1／房碼表單
- **意圖**：防止拒絕入房時使用者看不到對應原因。
- **前置條件**：兩頁房間在準備前停住；無效碼列用 MISS42。
- **輸入**：X 選「線上雙人」，輸入「小美」與兩列各自的房碼，點「加入房間」。
- **觀測通道**：X 的入房表單，A、B 的等候畫面。
- **預期輸出**：滿房列顯示「房間已滿」；無效碼列顯示「找不到房間，或房碼已失效」。X 仍留在入房表單。
- **必須不變**：滿房列原有的兩席。
- **預期 Red**：X 看見空白提示或兩列都顯示房滿。
- **需求依據**：FR-002、US1-2。

## US2 離線後在期限內續局

### Seams

| 公開入口 | 介面 | 能抓到 | 抓不到 |
|---|---|---|---|
| Store.sync／play／leave／assessRooms，搭配 savedGame／moves／members | D1、D2、D3、B3 定時評估 | 無 HTTP context 單一寫入路徑的資料效果，含回應或例外後已提交裁定；members 可讀有效席的 lastSeenAt | Bearer 解析、HTTP 錯誤映射、真排程接線、已離席者的 lastSeenAt |
| POST sync／moves／leave | B2、B3 | 真 HTTP 原身分、格式、每種期限拒絕的可見結果 | 排程並存時單一請求寫入歸因 |
| F3 離開、斷線、重整、返回、終局畫面 | F3 | 可操作性及原分頁身分恢復 | 交易歸因、精準邊界由後端案例保護 |

公開候選及時鐘依研究 §2–4。Service.sync／play／leave 的 Authorization 簽章保留為傳輸與資料層間的候選，研究未證實可單獨連真庫、關掉排程或其提交，故不增加中間層案例。OnlineRoom.evaluate／away／expired／checkIn／resign／play 可驗領域結果，無原憑證及提交；可寫入同一結果的同步、定時評估、其他受期限命令各自有業務效果，不能代替目標命令。HTTP 首讀用 Store 查詢，無法由首讀直接判定誰寫入。等待列首讀查未終局／原時間，若 Store 回傳型別公開 room.status 則同時斷言 paused；對拒絕後沒有快照的情境，該瞬間的持久化 room.status 缺唯讀公開入口。

#### S00 Store 同步續原席

- **類型**：TDD Slice
- **介面／seam**：D3／Store.sync、members、savedGame
- **意圖**：防止原身分同步未保存新的在線時間。
- **前置條件**：Store 一手局。
- **輸入**：B 以 B 雜湊及 T0+1s 的 Clock 同步。
- **觀測通道**：回傳 Membership；members、savedGame 首讀。
- **預期輸出**：回傳 B 原 ID；B.lastSeenAt=T0+1s。
- **必須不變**：A.lastSeenAt=T0，原棋局和第 1 手。
- **預期 Red**：同步成功但 B 時間仍 T0。
- **需求依據**：FR-010、FR-011

#### C77 提交失敗整筆落子回滾

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store.play、Connections、moves、savedGame
- **意圖**：防止同一落子的未承諾變更留在庫中。
- **前置條件**：Store 原局；第一回操作的公開 Connections 令 JDBC 提交在實際發生前回報資料存取失敗，之後恢復同庫連線。
- **輸入**：A 用原 gameId、手數 1、欄 1、鍵 51 送 play，故障回應後首讀，再用相同鍵和參數重試。
- **觀測通道**：操作回傳／例外、每次後新連線 savedGame、moves；重試再重播一次確認收據。
- **預期輸出**：故障後無棋步；恢復後同鍵成功確認一手，重播仍只一手且原收據等值。
- **必須不變**：先手、原局識別與 in_progress。
- **預期 Red**：發生失敗後已有第一手，或重試只回舊收據卻沒棋。
- **需求依據**：FR-015、FR-016

#### C51 定時評估可獨立保存到期結果

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／Store.assessRooms、savedGame、members
- **意圖**：防止無人操作時期限評估漏掉必要裁定。
- **前置條件**：Store 時限局，一手；同時覆蓋 X1、X2、X3。
- **輸入**：到關鍵時點只直接呼叫 assessRooms(Clock)，沒有 HTTP context 或其他命令；X2 再於 T0+54s 呼叫一次。
- **觀測通道**：每次呼叫返回後由新連線先 savedGame 再 members。
- **預期輸出**：X1 保存 timeout、B 勝；X2 首次 in_progress、無勝者，再次 void；X3 直接 void、無勝者。
- **必須不變**：原棋步、雙席與 lastSeenAt。
- **預期 Red**：X1 評估返回但首讀仍 in_progress。
- **需求依據**：FR-010、FR-015，plan B3

#### C46S 已逾期原席同步觸發勝負但不續期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、savedGame、members
- **意圖**：防止同步先續期而逃過到期。
- **前置條件**：Store 時限局 X1，一手。
- **輸入**：A 用原雜湊及 T0+30s Clock 同步。
- **觀測通道**：回傳及首讀 savedGame、members。
- **預期輸出**：A 仍可讀 finished；保存 timeout、B 勝，A 時間仍 T0。
- **必須不變**：原盤、席位及 B 時間。
- **預期 Red**：A 更新為 T0+30s 且局維持 in_progress。
- **需求依據**：FR-010、US2-4

#### C47S 到期者同步仍等待對手

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、savedGame、members
- **意圖**：防止 B 僅暫離時提前給 B 勝。
- **前置條件**：Store 時限局 X2。
- **輸入**：A 用原雜湊及 T0+30s Clock 同步。
- **觀測通道**：Membership 的 room.status，savedGame、members 首讀。
- **預期輸出**：paused、in_progress、無勝者；A 未續期。
- **必須不變**：原盤和雙席時間。
- **預期 Red**：保存 timeout、B 勝。
- **需求依據**：FR-010、US2-4

#### C48S 仍有資格者返回即裁定勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、savedGame、members
- **意圖**：防止 B 於自身期限內返回仍無終局。
- **前置條件**：按 C47S 建等待局。
- **輸入**：B 用原雜湊在 T0+31s 同步。
- **觀測通道**：回傳；savedGame、members 首讀。
- **預期輸出**：finished、保存 timeout、B 勝。
- **必須不變**：A 時間 T0、原棋盤。
- **預期 Red**：B 已返回但保存結果仍 in_progress。
- **需求依據**：FR-010、US2-4

#### C49S 兩席到期由同步保存作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、savedGame、members
- **意圖**：防止第二席到期被誤算成勝方。
- **前置條件**：Store 時限局 X3，同時與先後到期各跑；到期前須無終局。
- **輸入**：到所列邊界由原席以原雜湊同步；角色 A、B 各自分跑。
- **觀測通道**：savedGame、members 首讀。
- **預期輸出**：void、無勝者。
- **必須不變**：原棋步與雙席時間。
- **預期 Red**：保存 timeout 並指定勝者。
- **需求依據**：FR-010、US2-4

#### C50S 晚同步保留已存終局及原時鐘

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、savedGame、members
- **意圖**：防止已到期的晚同步重寫裁定或延期。
- **前置條件**：按 C46S 保存 B 勝；另按 C49S 保存 void。
- **輸入**：T0+61s，A 用原雜湊同步。
- **觀測通道**：回傳及 savedGame、members。
- **預期輸出**：仍讀到原裁定及勝方。
- **必須不變**：原棋步、結果以及 A.lastSeenAt=T0。
- **預期 Red**：讀到同勝負但 A.lastSeenAt 被延到 61 秒。
- **需求依據**：FR-010、FR-011、US2-4

#### C42S 暫離席落子不能續期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play、members、savedGame
- **意圖**：防止暫離原席拿落子當返回。
- **前置條件**：Store 二手局；A 當前，B 在 T0+2s 同步，A 維持 T0。
- **輸入**：A 憑原雜湊、正確 gameId、手數 3、欄 1、T0+5s 落子。
- **觀測通道**：公開拒絕及 members、savedGame 首讀。
- **預期輸出**：落子遭拒，原局未裁定。
- **必須不變**：兩手及 A.lastSeenAt=T0、B.lastSeenAt=T0+2s。
- **預期 Red**：落子後 A.lastSeenAt=T0+5s。
- **需求依據**：FR-009、FR-010、US2-2

#### C43S 暫離原席離開仍依認輸規則

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.leave、members、savedGame
- **意圖**：防止未到期但暫離的合法離開被當成重連。
- **前置條件**：Store 一手局；B 在 T0+2s 同步，A 維持 T0。
- **輸入**：A 憑原雜湊、鍵 60 於 T0+5s leave。
- **觀測通道**：回傳、savedGame、members 首讀。
- **預期輸出**：A 釋席，B 勝、resignation。
- **必須不變**：原一手及 B.lastSeenAt=T0+2s；A 離席時間不可讀。
- **預期 Red**：A 仍佔席，或遊戲還在 paused。
- **需求依據**：FR-008、FR-010、US2-1

#### C52S 到期的當前 A 落子（獨立資料層）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.play、savedGame、members
- **意圖**：防止此合法原身分的期限分支未呈現應有結果。
- **前置條件**：Store 時限局，X1 二手局，A 當前。
- **輸入**：A／手數 3／欄 1；帶前置的原 gameId；用新鍵 61。指定 Instant／Clock；原身分以 tokenHash 加入命令，使用相符 requestHash。
- **觀測通道**：目標操作返回或拋出後，先用獨立連線 savedGame 再 members，無 HTTP context 或其他命令。
- **預期輸出**：公開呼叫遭拒；timeout、B 勝。
- **必須不變**：兩席仍在、原棋步與原時間。
- **預期 Red**：應存 B 勝卻首讀 in_progress。
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### C53S 在線當前 B 落子遇 A 到期（獨立資料層）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.play、savedGame、members
- **意圖**：防止此合法原身分的期限分支未呈現應有結果。
- **前置條件**：Store 時限局，X1 一手局，B 當前。
- **輸入**：B／手數 2／欄 2；帶前置的原 gameId；用新鍵 61。指定 Instant／Clock；原身分以 tokenHash 加入命令，使用相符 requestHash。
- **觀測通道**：目標操作返回或拋出後，先用獨立連線 savedGame 再 members，無 HTTP context 或其他命令。
- **預期輸出**：公開呼叫遭拒；timeout、B 勝。
- **必須不變**：兩席仍在、原棋步與原時間。
- **預期 Red**：誤接受 B 的第 2 手。
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### C54aS A 到期且 B 暫離，當前 A 落子（獨立資料層）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.play、savedGame、members
- **意圖**：防止此合法原身分的期限分支未呈現應有結果。
- **前置條件**：Store 時限局，X2 二手局，A 當前。
- **輸入**：A／手數 3／欄 1；帶前置的原 gameId；用新鍵 61。指定 Instant／Clock；原身分以 tokenHash 加入命令，使用相符 requestHash。
- **觀測通道**：目標操作返回或拋出後，先用獨立連線 savedGame 再 members，無 HTTP context 或其他命令。
- **預期輸出**：公開呼叫遭拒；in_progress、無勝者，繼續等待。僅斷言首讀未裁定，若回傳公開 Room 可見則斷言 paused。
- **必須不變**：兩席仍在、原棋步與原時間。
- **預期 Red**：誤保存 B 勝，或 A 時間被續期。
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### C54bS A 到期且 B 暫離，當前 B 落子（獨立資料層）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.play、savedGame、members
- **意圖**：防止此合法原身分的期限分支未呈現應有結果。
- **前置條件**：Store 時限局，X2 一手局，B 當前。
- **輸入**：B／手數 2／欄 2；帶前置的原 gameId；用新鍵 61。指定 Instant／Clock；原身分以 tokenHash 加入命令，使用相符 requestHash。
- **觀測通道**：目標操作返回或拋出後，先用獨立連線 savedGame 再 members，無 HTTP context 或其他命令。
- **預期輸出**：公開呼叫遭拒；in_progress、無勝者，繼續等待。僅斷言首讀未裁定，若回傳公開 Room 可見則斷言 paused。
- **必須不變**：兩席仍在、原棋步與原時間。
- **預期 Red**：誤接受 B 的第 2 手，或 B 被續期。
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### C55S 兩席均到期後當前席落子（獨立資料層）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.play、savedGame、members
- **意圖**：防止此合法原身分的期限分支未呈現應有結果。
- **前置條件**：Store 時限局，X3 二手局由 A、一手局由 B。
- **輸入**：A／手數 3／欄 1；B／手數 2／欄 2；帶前置的原 gameId；用新鍵 61。指定 Instant／Clock；原身分以 tokenHash 加入命令，使用相符 requestHash。
- **觀測通道**：目標操作返回或拋出後，先用獨立連線 savedGame 再 members，無 HTTP context 或其他命令。
- **預期輸出**：公開呼叫遭拒；void、無勝者。
- **必須不變**：兩席仍在、原棋步與原時間。
- **預期 Red**：首讀 in_progress 或判某席獲勝。
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### C56S 到期 A 離席遭拒但保存裁定（獨立資料層）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.leave、savedGame、members
- **意圖**：防止此合法原身分的期限分支未呈現應有結果。
- **前置條件**：Store 時限局，X1 一手局。
- **輸入**：A；帶原 roomId，用新鍵 62。指定 Instant／Clock；原身分以 tokenHash 加入命令，使用相符 requestHash。
- **觀測通道**：目標操作返回或拋出後，先用獨立連線 savedGame 再 members，無 HTTP context 或其他命令。
- **預期輸出**：公開呼叫遭拒；timeout、B 勝，A 仍有原席紀錄。
- **必須不變**：雙席紀錄、原棋步與原時間。
- **預期 Red**：首讀仍 in_progress，或 A 已被錯誤釋席。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### C57S 在線 B 離席仍保留先得逾時勝（獨立資料層）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.leave、savedGame、members
- **意圖**：防止此合法原身分的期限分支未呈現應有結果。
- **前置條件**：Store 時限局，X1 一手局。
- **輸入**：B；帶原 roomId，用新鍵 62。指定 Instant／Clock；原身分以 tokenHash 加入命令，使用相符 requestHash。
- **觀測通道**：目標操作返回或拋出後，先用獨立連線 savedGame 再 members，無 HTTP context 或其他命令。
- **預期輸出**：公開呼叫成功；timeout、B 勝，僅 B 釋席。
- **必須不變**：原棋步及 A 的席和時間；離席 B 時間無公開讀取。
- **預期 Red**：誤判 B 認輸，或 B 仍佔席。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### C58S B 暫離未到期而到期 A 離席（獨立資料層）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.leave、savedGame、members
- **意圖**：防止此合法原身分的期限分支未呈現應有結果。
- **前置條件**：Store 時限局，X2 一手局。
- **輸入**：A；帶原 roomId，用新鍵 62。指定 Instant／Clock；原身分以 tokenHash 加入命令，使用相符 requestHash。
- **觀測通道**：目標操作返回或拋出後，先用獨立連線 savedGame 再 members，無 HTTP context 或其他命令。
- **預期輸出**：公開呼叫遭拒；in_progress、無勝者，繼續等待。僅斷言首讀未裁定，若回傳公開 Room 可見則斷言 paused。
- **必須不變**：雙席紀錄、原棋步與原時間。
- **預期 Red**：誤判認輸或移除 A。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### C59S 未到期但暫離的 B 主動離席（獨立資料層）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.leave、savedGame、members
- **意圖**：防止此合法原身分的期限分支未呈現應有結果。
- **前置條件**：Store 時限局，X2 一手局。
- **輸入**：B；帶原 roomId，用新鍵 62。指定 Instant／Clock；原身分以 tokenHash 加入命令，使用相符 requestHash。
- **觀測通道**：目標操作返回或拋出後，先用獨立連線 savedGame 再 members，無 HTTP context 或其他命令。
- **預期輸出**：公開呼叫成功；resignation、A 勝，僅 B 釋席。
- **必須不變**：原棋步及 A 的席和時間；離席 B 時間無公開讀取。
- **預期 Red**：誤判 B 已逾期或留在 in_progress。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### C60S 兩席到期後原席要求離席（獨立資料層）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.leave、savedGame、members
- **意圖**：防止此合法原身分的期限分支未呈現應有結果。
- **前置條件**：Store 時限局，X3 一手局，角色 A、B 分跑。
- **輸入**：A 或 B；帶原 roomId，用新鍵 62。指定 Instant／Clock；原身分以 tokenHash 加入命令，使用相符 requestHash。
- **觀測通道**：目標操作返回或拋出後，先用獨立連線 savedGame 再 members，無 HTTP context 或其他命令。
- **預期輸出**：公開呼叫遭拒；void、無勝者。
- **必須不變**：雙席紀錄、原棋步與原時間。
- **預期 Red**：回逾期但首讀仍是 in_progress。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### C79S 逾期重播舊收據保留本次時效裁定（獨立資料層）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.play、savedGame、members
- **意圖**：防止此合法原身分的期限分支未呈現應有結果。
- **前置條件**：Store 時限局，X1 一手局，原 A 第 1 手的成功鍵為 5。
- **輸入**：A／原鍵 5／手數 1／欄 1；原 gameId 與原請求鍵。指定 Instant／Clock；原身分以 tokenHash 加入命令，使用相符 requestHash。
- **觀測通道**：目標操作返回或拋出後，先用獨立連線 savedGame 再 members，無 HTTP context 或其他命令。
- **預期輸出**：讀回原操作結果；timeout、B 勝；A 的已確認首手沒有新增。
- **必須不變**：原棋步、原席和原時間。
- **預期 Red**：回舊收據但首讀仍 in_progress。
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### H00 原身分同步同一盤

- **類型**：TDD Slice
- **介面／seam**：B3／sync，members、savedGame
- **意圖**：防止同步返回其他玩家身分。
- **前置條件**：HTTP 一手局。
- **輸入**：B 在 T0+1s 用原 Bearer 同步原房。
- **觀測通道**：HTTP 回應、members。
- **預期輸出**：200、youMemberId=B、playing、canAct=true、原一手，下一手為 B 的第 2 手；B.lastSeenAt=T0+1s。
- **必須不變**：A 原席及時間、棋局與棋步。
- **預期 Red**：回應把 A 當請求者。
- **需求依據**：FR-004、FR-010、FR-011

#### C39 4.999 秒仍可行棋

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止在 5 秒門檻前提前暫停。
- **前置條件**：HTTP 二手局；A 在 T0+2s 同步，B 維持 T0。
- **輸入**：A 在 T0+4.999s 送原 gameId、手數 3、欄 1。
- **觀測通道**：HTTP room、receipt 及 savedGame。
- **預期輸出**：200、已確認第 3 手、下一席 B。
- **必須不變**：前兩步與兩席時間。
- **預期 Red**：409 GAME_PAUSED。
- **需求依據**：FR-005、FR-009、FR-010

#### C40 正好 5 秒拒絕在線席落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／moves、savedGame、members
- **意圖**：防止門檻含等於時仍接受落子。
- **前置條件**：HTTP 二手局；A 在 T0+2s 同步，B 維持 T0。
- **輸入**：在 T0+5s 或 T0+5.001s 分跑，A 用原 gameId、手數 3、欄 1。
- **觀測通道**：HTTP、savedGame、members 首讀。
- **預期輸出**：409 GAME_PAUSED，未裁定。
- **必須不變**：兩手及兩席時間。
- **預期 Red**：200 且第 3 手已存。
- **需求依據**：FR-009、FR-010、US2-2

#### H02 暫停局房碼不能接管

- **類型**：TDD Slice
- **介面／seam**：B1、D1／join、members
- **意圖**：防止斷線造成房碼被用來取得原席。
- **前置條件**：按 C40 前置，先由 A 在 T0+5s 同步讀到 paused。
- **輸入**：X 用原碼與暱稱「小美」送新申請。
- **觀測通道**：HTTP、members 首讀。
- **預期輸出**：409 ROOM_UNAVAILABLE。
- **必須不變**：A、B 原席與原時間。
- **預期 Red**：201 把暫離席交給 X。
- **需求依據**：FR-011、FR-016

#### C41 29.999 秒原身分返回同席

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／sync、savedGame、members
- **意圖**：防止未到期的原玩家無法原位續局。
- **前置條件**：HTTP 一手局；A 維持 T0，B 在 T0+26s 同步。
- **輸入**：A 用原 Bearer 在 T0+29.999s 同步。
- **觀測通道**：HTTP room、保存棋步及 members。
- **預期輸出**：200、playing、canAct=true、youMemberId=A、lastSeenAt=T0+29.999s；下一手為 B 的第 2 手。
- **必須不變**：原席、盤、B 在 26s 的時間。
- **預期 Red**：200 但 room 仍 paused 或 A 換席。
- **需求依據**：FR-010、FR-011、SC-004、US2-3

#### C42H 暫離原席不經同步送落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／moves、members、savedGame
- **意圖**：防止未到期的暫離席用落子取代同步。
- **前置條件**：HTTP 二手局，A 當前；B T0+2s 同步。
- **輸入**：T0+5s，A 用原 Bearer、原 gameId、手數 3、欄 1。
- **觀測通道**：HTTP、members 與 savedGame 首讀。
- **預期輸出**：409 GAME_PAUSED。
- **必須不變**：兩手、in_progress 及 A 的 T0。
- **預期 Red**：回拒絕但 A.lastSeenAt 被刷新。
- **需求依據**：FR-009、FR-010

#### C44 服務重啟在原期限內讀回棋局

- **類型**：TDD Slice
- **介面／seam**：B3／sync，Store.savedGame
- **意圖**：防止服務重啟遺失最後一手及原座位。
- **前置條件**：HTTP 一手局；A 在 T0 下第 1 欄，B 於 T0+4s 同步，保存原棋局及席。
- **輸入**：關閉 HTTP，保留該庫與原時鐘，T0+6s 重新啟動並以 A 原 Bearer 同步；先用 savedGame 取證再送同步。
- **觀測通道**：重啟後 savedGame、同步 room。
- **預期輸出**：首讀原 ID 和棋步 (1,1)；同步 200，原 A、B 席、底列欄 1 紅、手數 1、B 第 2 手。
- **必須不變**：原 ID、席位及 in_progress。
- **預期 Red**：重啟後新房、空盤或 A 原憑證無法返回。
- **需求依據**：FR-011、FR-015、SC-004、US2-3

#### C45 房碼或已離席憑證不能同步

- **類型**：TDD Slice
- **介面／seam**：B3／sync
- **意圖**：防止僅憑房碼或已釋出的身分讀房。
- **前置條件**：HTTP 雙席房；舊憑證列先由 B 主動離開並確認釋席。
- **輸入**：各跑一次：X 持自己的 Bearer 及原房 ID、以房碼填入 Bearer、用已離席 B 原 Bearer。
- **觀測通道**：HTTP 全回應。
- **預期輸出**：X 與 B 為 403 ROOM_FORBIDDEN；房碼作憑證依驗證拒絕；各列皆無房間快照。
- **必須不變**：無；查詢錯權限的回應不能讀到原席。
- **預期 Red**：200 回 room 或訊息。
- **需求依據**：FR-011、FR-016、US2-3

#### C36 有資格離席判對手勝（含 C43 離開）

- **類型**：TDD Slice
- **介面／seam**：B3、D2／leave、savedGame、members
- **意圖**：防止有效原席離開未結束對局。
- **前置條件**：HTTP 一手局；分跑 T0 進行中，以及 A 維持 T0、B T0+2s 同步、T0+5s 確認 A 暫離但未到期。
- **輸入**：A 於指定時點帶原 Bearer 和新鍵離開。
- **觀測通道**：HTTP、savedGame、members 首讀；裁定確認後 B 同步看 finished。
- **預期輸出**：200，A 釋席、B 勝、resignation；B 的快照下一手為空。
- **必須不變**：原 1 手與 B 原時鐘；先於 B 再同步觀察。
- **預期 Red**：A 離開 200，保存棋局仍 in_progress。
- **需求依據**：FR-008、FR-010、US2-1

#### C37 已裁定離開只釋席

- **類型**：TDD Slice
- **介面／seam**：B3、D2／leave、savedGame、members
- **意圖**：防止舊裁定被晚離席覆寫。
- **前置條件**：HTTP 直連四，A 已勝。
- **輸入**：B 用原憑證及新鍵離房。
- **觀測通道**：HTTP、savedGame、members。
- **預期輸出**：200，釋放 B。
- **必須不變**：connect_four、A 勝、7 手。
- **預期 Red**：改判 resignation 或刪掉棋步。
- **需求依據**：FR-008、FR-016

#### C38 房外訪客不能離席

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2／leave、savedGame、members
- **意圖**：防止房外命令釋放原席。
- **前置條件**：HTTP 一手局。
- **輸入**：X 用自己的 Bearer、新鍵、原 roomId 離房。
- **觀測通道**：回應、savedGame、members。
- **預期輸出**：403 ROOM_FORBIDDEN，無快照。
- **必須不變**：兩席、原一手及 in_progress。
- **預期 Red**：403 但 A 的席消失。
- **需求依據**：FR-016

#### C46H 到期者同步只能讀既定業務結果

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／sync、savedGame、members
- **意圖**：防止到期的原身分仍可操作。
- **前置條件**：HTTP 時限局 X1。
- **輸入**：A 在 T0+30s 以原 Bearer 同步。
- **觀測通道**：HTTP、savedGame、members 首讀。
- **預期輸出**：200、finished、canAct=false、timeout、B 勝；保存相同裁定。
- **必須不變**：原盤及 A 的 T0。
- **預期 Red**：room.canAct=true 或 A 時間變成 30s。
- **需求依據**：FR-010、US2-4

#### C47H 到期 A 對暫離 B 只能讀等待

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／sync、savedGame、members
- **意圖**：防止對還沒返回的 B 太早判勝。
- **前置條件**：HTTP 時限局 X2。
- **輸入**：A 在 T0+30s 以原 Bearer 同步。
- **觀測通道**：HTTP、savedGame、members。
- **預期輸出**：200、paused、canAct=false，savedGame 仍 in_progress、無勝者。
- **必須不變**：原盤和雙席時間。
- **預期 Red**：room 顯示 finished、B 勝。
- **需求依據**：FR-010、US2-4

#### C48H 暫離 B 有資格返回並獲勝

- **類型**：TDD Slice
- **介面／seam**：B3、D2／sync、savedGame
- **意圖**：防止 B 回來後仍看不到應有結果。
- **前置條件**：照 C47H 建立等待。
- **輸入**：B 在 T0+31s 用原 Bearer 同步。
- **觀測通道**：HTTP、savedGame。
- **預期輸出**：200、finished、timeout、B 勝、無下一手；保存同裁定。
- **必須不變**：原盤及席位。
- **預期 Red**：200 但仍「等待重連」且無裁定。
- **需求依據**：FR-010、US2-4

#### C49H 兩席同時與先後到期皆作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／sync、savedGame、members
- **意圖**：防止第二次到期被判成某方勝。
- **前置條件**：HTTP 時限局 X3，兩個時序分跑；確認此前無終局。
- **輸入**：在所列時點，以 A 原 Bearer 同步；另列以 B 原 Bearer 同步。
- **觀測通道**：HTTP、savedGame、members。
- **預期輸出**：200、finished、canAct=false、void、winnerMemberId=null、無下一手。
- **必須不變**：原盤及雙席最後時間。
- **預期 Red**：room 或 savedGame 的勝者不為 null。
- **需求依據**：FR-010、US2-4

#### C50H 晚返回只讀既有終局

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／sync、savedGame、members
- **意圖**：防止晚回來的原玩家覆寫終局。
- **前置條件**：C46H 的 timeout 與 C49H 的 void 各跑一次。
- **輸入**：T0+61s A 用原 Bearer 同步。
- **觀測通道**：HTTP、savedGame、members。
- **預期輸出**：200、canAct=false，原裁定和原勝者。
- **必須不變**：原棋盤、原結果及 A.lastSeenAt=T0。
- **預期 Red**：晚回 200 且 A 重新有操作權或原時間延後。
- **需求依據**：FR-010、FR-011、US2-4

#### C52H 到期的當前 A 落子（HTTP）

- **類型**：TDD Slice
- **介面／seam**：B2／moves，Store.savedGame、members
- **意圖**：防止此合法原身分的期限分支未呈現應有結果。
- **前置條件**：HTTP 時限局，X1 二手局，A 當前。
- **輸入**：A／手數 3／欄 1；帶前置的原 gameId；用新鍵 61。指定業務 Clock；用該席原 Bearer。
- **觀測通道**：HTTP 回應後，先用獨立連線 savedGame 再 members；停掉玩家輪詢，避開其他手動命令。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；timeout、B 勝。
- **必須不變**：兩席仍在、原棋步與原時間。
- **預期 Red**：應存 B 勝卻首讀 in_progress。
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### C53H 在線當前 B 落子遇 A 到期（HTTP）

- **類型**：TDD Slice
- **介面／seam**：B2／moves，Store.savedGame、members
- **意圖**：防止此合法原身分的期限分支未呈現應有結果。
- **前置條件**：HTTP 時限局，X1 一手局，B 當前。
- **輸入**：B／手數 2／欄 2；帶前置的原 gameId；用新鍵 61。指定業務 Clock；用該席原 Bearer。
- **觀測通道**：HTTP 回應後，先用獨立連線 savedGame 再 members；停掉玩家輪詢，避開其他手動命令。
- **預期輸出**：HTTP 409 GAME_FINISHED；timeout、B 勝。
- **必須不變**：兩席仍在、原棋步與原時間。
- **預期 Red**：誤接受 B 的第 2 手。
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### C54aH A 到期且 B 暫離，當前 A 落子（HTTP）

- **類型**：TDD Slice
- **介面／seam**：B2／moves，Store.savedGame、members
- **意圖**：防止此合法原身分的期限分支未呈現應有結果。
- **前置條件**：HTTP 時限局，X2 二手局，A 當前。
- **輸入**：A／手數 3／欄 1；帶前置的原 gameId；用新鍵 61。指定業務 Clock；用該席原 Bearer。
- **觀測通道**：HTTP 回應後，先用獨立連線 savedGame 再 members；停掉玩家輪詢，避開其他手動命令。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；in_progress、無勝者，繼續等待。僅斷言首讀未裁定，若回傳公開 Room 可見則斷言 paused。
- **必須不變**：兩席仍在、原棋步與原時間。
- **預期 Red**：誤保存 B 勝，或 A 時間被續期。
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### C54bH A 到期且 B 暫離，當前 B 落子（HTTP）

- **類型**：TDD Slice
- **介面／seam**：B2／moves，Store.savedGame、members
- **意圖**：防止此合法原身分的期限分支未呈現應有結果。
- **前置條件**：HTTP 時限局，X2 一手局，B 當前。
- **輸入**：B／手數 2／欄 2；帶前置的原 gameId；用新鍵 61。指定業務 Clock；用該席原 Bearer。
- **觀測通道**：HTTP 回應後，先用獨立連線 savedGame 再 members；停掉玩家輪詢，避開其他手動命令。
- **預期輸出**：HTTP 409 GAME_PAUSED；in_progress、無勝者，繼續等待。僅斷言首讀未裁定，若回傳公開 Room 可見則斷言 paused。
- **必須不變**：兩席仍在、原棋步與原時間。
- **預期 Red**：誤接受 B 的第 2 手，或 B 被續期。
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### C55H 兩席均到期後當前席落子（HTTP）

- **類型**：TDD Slice
- **介面／seam**：B2／moves，Store.savedGame、members
- **意圖**：防止此合法原身分的期限分支未呈現應有結果。
- **前置條件**：HTTP 時限局，X3 二手局由 A、一手局由 B。
- **輸入**：A／手數 3／欄 1；B／手數 2／欄 2；帶前置的原 gameId；用新鍵 61。指定業務 Clock；用該席原 Bearer。
- **觀測通道**：HTTP 回應後，先用獨立連線 savedGame 再 members；停掉玩家輪詢，避開其他手動命令。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；void、無勝者。
- **必須不變**：兩席仍在、原棋步與原時間。
- **預期 Red**：首讀 in_progress 或判某席獲勝。
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### C56H 到期 A 離席遭拒但保存裁定（HTTP）

- **類型**：TDD Slice
- **介面／seam**：B3／leave，Store.savedGame、members
- **意圖**：防止此合法原身分的期限分支未呈現應有結果。
- **前置條件**：HTTP 時限局，X1 一手局。
- **輸入**：A；帶原 roomId，用新鍵 62。指定業務 Clock；用該席原 Bearer。
- **觀測通道**：HTTP 回應後，先用獨立連線 savedGame 再 members；停掉玩家輪詢，避開其他手動命令。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；timeout、B 勝，A 仍有原席紀錄。
- **必須不變**：雙席紀錄、原棋步與原時間。
- **預期 Red**：首讀仍 in_progress，或 A 已被錯誤釋席。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### C57H 在線 B 離席仍保留先得逾時勝（HTTP）

- **類型**：TDD Slice
- **介面／seam**：B3／leave，Store.savedGame、members
- **意圖**：防止此合法原身分的期限分支未呈現應有結果。
- **前置條件**：HTTP 時限局，X1 一手局。
- **輸入**：B；帶原 roomId，用新鍵 62。指定業務 Clock；用該席原 Bearer。
- **觀測通道**：HTTP 回應後，先用獨立連線 savedGame 再 members；停掉玩家輪詢，避開其他手動命令。
- **預期輸出**：HTTP 200；timeout、B 勝，僅 B 釋席。
- **必須不變**：原棋步及 A 的席和時間；離席 B 時間無公開讀取。
- **預期 Red**：誤判 B 認輸，或 B 仍佔席。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### C58H B 暫離未到期而到期 A 離席（HTTP）

- **類型**：TDD Slice
- **介面／seam**：B3／leave，Store.savedGame、members
- **意圖**：防止此合法原身分的期限分支未呈現應有結果。
- **前置條件**：HTTP 時限局，X2 一手局。
- **輸入**：A；帶原 roomId，用新鍵 62。指定業務 Clock；用該席原 Bearer。
- **觀測通道**：HTTP 回應後，先用獨立連線 savedGame 再 members；停掉玩家輪詢，避開其他手動命令。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；in_progress、無勝者，繼續等待。僅斷言首讀未裁定，若回傳公開 Room 可見則斷言 paused。
- **必須不變**：雙席紀錄、原棋步與原時間。
- **預期 Red**：誤判認輸或移除 A。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### C59H 未到期但暫離的 B 主動離席（HTTP）

- **類型**：TDD Slice
- **介面／seam**：B3／leave，Store.savedGame、members
- **意圖**：防止此合法原身分的期限分支未呈現應有結果。
- **前置條件**：HTTP 時限局，X2 一手局。
- **輸入**：B；帶原 roomId，用新鍵 62。指定業務 Clock；用該席原 Bearer。
- **觀測通道**：HTTP 回應後，先用獨立連線 savedGame 再 members；停掉玩家輪詢，避開其他手動命令。
- **預期輸出**：HTTP 200；resignation、A 勝，僅 B 釋席。
- **必須不變**：原棋步及 A 的席和時間；離席 B 時間無公開讀取。
- **預期 Red**：誤判 B 已逾期或留在 in_progress。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### C60H 兩席到期後原席要求離席（HTTP）

- **類型**：TDD Slice
- **介面／seam**：B3／leave，Store.savedGame、members
- **意圖**：防止此合法原身分的期限分支未呈現應有結果。
- **前置條件**：HTTP 時限局，X3 一手局，角色 A、B 分跑。
- **輸入**：A 或 B；帶原 roomId，用新鍵 62。指定業務 Clock；用該席原 Bearer。
- **觀測通道**：HTTP 回應後，先用獨立連線 savedGame 再 members；停掉玩家輪詢，避開其他手動命令。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；void、無勝者。
- **必須不變**：雙席紀錄、原棋步與原時間。
- **預期 Red**：回逾期但首讀仍是 in_progress。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### C79H 逾期重播舊收據保留本次時效裁定（HTTP）

- **類型**：TDD Slice
- **介面／seam**：B2／moves，Store.savedGame、members
- **意圖**：防止此合法原身分的期限分支未呈現應有結果。
- **前置條件**：HTTP 時限局，X1 一手局，原 A 第 1 手的成功鍵為 5。
- **輸入**：A／原鍵 5／手數 1／欄 1；原 gameId 與原請求鍵。指定業務 Clock；用該席原 Bearer。
- **觀測通道**：HTTP 回應後，先用獨立連線 savedGame 再 members；停掉玩家輪詢，避開其他手動命令。
- **預期輸出**：HTTP 200、原收據；timeout、B 勝；A 的已確認首手沒有新增。
- **必須不變**：原棋步、原席和原時間。
- **預期 Red**：回舊收據但首讀仍 in_progress。
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### C80 已保存的定時裁定跨重啟

- **類型**：TDD Slice
- **介面／seam**：B3、D2／Store.assessRooms、savedGame、sync
- **意圖**：防止服務重啟後遺失已完成的定時裁定。
- **前置條件**：HTTP 一手局；B T0+26s 同步後停止 HTTP，保留庫。
- **輸入**：T0+30s 直接 assessRooms；先 savedGame 確認；重啟 HTTP 後在第一個同步之前再 savedGame，最後 B 用原 Bearer 同步。
- **觀測通道**：兩次保存讀取及最後 room。
- **預期輸出**：兩次保存值均為原局、(1,1)、timeout、B 勝；HTTP 同裁定且未開放落子。
- **必須不變**：原棋局 ID、棋步、已裁定勝方。
- **預期 Red**：重啟後同步前首讀退回 in_progress。
- **需求依據**：FR-010、FR-015


#### AJ2 原分頁斷線後返回或到期（C41、C44、C49）

- **類型**：Acceptance Journey
- **介面／seam**：F3、F2、B3／雙頁原席、斷線與裁定畫面
- **意圖**：防止重整或逾時後頁面遺失最後確認的棋局。
- **前置條件**：兩頁房間；使用全新房分別跑返回、雙逾時兩列，業務時鐘在 T0。
- **輸入**：
  1. A 點第 1 欄，B 等第 1 手可見。
  2. 暫停 A 頁連線，在 T0+5s 由 B 查看房間。
  3. 返回列在 T0+29.999s 前只由 B 於 T0+26s 同步，然後恢復 A 連線並重整原頁。雙逾時列讓 B 在步驟 2 的同步後也斷線，A 不返回；當 B 最後確認在線再滿 30s，恢復 B 連線並重整原頁。
- **觀測通道**：同一原頁的暱稱／席、回合、房間、棋盤與欄控制，以及實際同步快照。
- **預期輸出**：
  1. 雙頁同一盤，底列欄 1 一顆紅棋，輪到 B。
  2. B 看到「等待重連」，欄停用且保留該棋。
  3. 返回列 A 為原座位，雙頁保留原盤與原局，輪到 下一手為 B 的第 2 手。雙逾時列 B 看見「對局作廢。雙方重連均已逾時」，保留原盤且所有欄停用。
- **必須不變**：第一次確認的房間、席位與落點。
- **預期 Red**：A 在期限內重整後回到模式選單，或雙逾期的原分頁仍可下棋。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4。

#### C36F 確認離開後對手看見認輸（C36）

- **類型**：TDD Slice
- **介面／seam**：F3／「離開房間」與對手結果畫面
- **意圖**：防止合法認輸後對手仍看見可行棋的盤面。
- **前置條件**：兩頁房間，A 已下第 1 欄，B 當前。
- **輸入**：A 點「離開房間」，確認「離開將判為認輸」。
- **觀測通道**：B 的提示、盤面與欄可用性。
- **預期輸出**：B 顯示「小華獲勝。小明已認輸」，所有欄停用。
- **必須不變**：底列欄 1 的紅棋和已確認手數 1。
- **預期 Red**：B 仍看到「輪到你了」且欄可按。
- **需求依據**：FR-008、US2-1。

## US3 在同一房間交換訊息

### Seams

| 公開入口 | 介面 | 能抓到 | 抓不到 |
|---|---|---|---|
| POST messages、GET messages，Store.savedGame／members 作首讀 | B4、D2、D3、D4 | 讀寫授權、排序、純文字傳輸、續期及棋步副作用；跨重啟讀回持久資料 | 排程並跑時裁定寫入者；沒有公開訊息 Store 可直接呼叫 |
| F4 聊天清單、訊息輸入與送出 | F4 | 發訊者、字面文字、原頁重整、房外可見性與提示 | 鎖、收據儲存或精確期限 |
| POST sync | B3 | 原分頁身分和恢復所見的清單 | 首次只讀，因同步可能更新在線或裁定 |

到期發訊只有 HTTP POST messages 有操作證據。GET messages、savedGame、members 各只能讀各自的資料。Store.sync／play／leave／assessRooms 能更改棋局結果，但無發訊適用等價性。對照研究 §3–4、OpenAPI info、sendMessage 與 listMessages。

#### C66 房內訊息保存純文字與排序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST 和 GET messages
- **意圖**：防止同房兩席看到不同的訊息順序。
- **前置條件**：環境「資料庫」「時間」；分跑 HTTP 雙席房、HTTP 一手局、HTTP 直連四。
- **輸入**：A 送 messageText=「先手」、鍵 71；B 送 messageText=「收到」、鍵 72。
- **觀測通道**：兩回應收據、兩席 GET messages；savedGame。
- **預期輸出**：兩次 200，兩席 messages 逐項一致，依序為 (1,A,小明,先手)、(2,B,小華,收到)。
- **必須不變**：原棋步和顯示回合；無局仍無局，終局仍原結果。
- **預期 Red**：A 和 B 讀到不同順序或任一發訊者錯誤。
- **需求依據**：FR-012、FR-015、SC-005、US3-1

#### C67 重啟恢復棋步與相同訊息順序

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D4／GET messages、savedGame、sync
- **意圖**：防止已確認訊息在服務重啟後消失或重排。
- **前置條件**：房內一則，B 再以鍵 72 送「收到」；T0+4s 由 B 同步一次。
- **輸入**：在 T0+6s 關閉並重啟 HTTP 保留原庫；先 GET messages 和 savedGame，再由 A 以原 Bearer sync。
- **觀測通道**：GET 清單、保存棋步、A 的同步房間。
- **預期輸出**：同步前後兩則仍為小明「先手」、小華「收到」，順序 1、2；原 A 席、同房與原盤、第 2 手輪 B。
- **必須不變**：兩筆訊息、原棋局及已確認落點。
- **預期 Red**：重啟後首次 GET 只有一則或排序對調。
- **需求依據**：FR-012、FR-015、SC-004、US3-1

#### C68a 房外 GET 不洩露訊息

- **類型**：TDD Slice
- **介面／seam**：B4／GET messages
- **意圖**：防止第三方讀到房內訊息。
- **前置條件**：房內一則。
- **輸入**：X 用自己 Bearer 對原房 GET messages。
- **觀測通道**：X 全回應與 A GET。
- **預期輸出**：403 ROOM_FORBIDDEN，X 得不到任何訊息；A 仍可讀原一則。
- **必須不變**：原一則和序號。
- **預期 Red**：403 回應內附「先手」或完整訊息資料。
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### C68b 房外 POST 不新增訊息

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET messages
- **意圖**：防止房外拒絕時仍寫入訊息。
- **前置條件**：房內一則。
- **輸入**：X 用自己 Bearer 送 messageText=「訪客」、鍵 73。
- **觀測通道**：HTTP、A GET messages。
- **預期輸出**：403 ROOM_FORBIDDEN，無訊息與房間。
- **必須不變**：原清單只有序號 1 的「先手」。
- **預期 Red**：403 但 A 讀到 X 的文字。
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### C68c 房外同步不洩露訊息

- **類型**：TDD Slice
- **介面／seam**：B3、B4／sync、GET messages
- **意圖**：防止房外透過整房快照繞過聊天授權。
- **前置條件**：房內一則。
- **輸入**：X 用自己 Bearer 對原房 sync。
- **觀測通道**：HTTP 完整回應、A 的 GET。
- **預期輸出**：403 ROOM_FORBIDDEN，X 無房間快照及訊息。
- **必須不變**：A 的清單仍恰一筆。
- **預期 Red**：X 回應包含「先手」。
- **需求依據**：FR-013、FR-016、SC-005

#### C69a 純空白訊息拒絕

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET messages
- **意圖**：防止只有空白的文字進入房間。
- **前置條件**：房內一則。
- **輸入**：B 送兩個 U+0020 空格，鍵 74。
- **觀測通道**：HTTP 及 GET messages。
- **預期輸出**：400 MESSAGE_BLANK，message 有可理解繁中提示。
- **必須不變**：原清單只有序號 1。
- **預期 Red**：200 或 GET 多一則空白。
- **需求依據**：FR-013、US3-2

#### C69b 101 碼位訊息拒絕

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET messages
- **意圖**：防止超過上限的訊息仍被保存。
- **前置條件**：房內一則。
- **輸入**：B 送 101 個「好」，鍵 75。
- **觀測通道**：HTTP 及 GET messages。
- **預期輸出**：400 MESSAGE_TOO_LONG，message 有可理解繁中提示。
- **必須不變**：原清單只有序號 1。
- **預期 Red**：200 且 GET 出現截斷或完整的額外一則。
- **需求依據**：FR-013、US3-2

#### C70 1 到 100 Unicode 碼位原樣保存

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET messages
- **意圖**：防止以 UTF-16 單元數錯誤限制補充平面文字。
- **前置條件**：房內一則。
- **輸入**：B 在三個獨立房各送一則：一個「好」、99 個「好」、100 個 U+1F642「🙂」。
- **觀測通道**：HTTP 收據及 A GET。
- **預期輸出**：三列都是 200、唯讀第二筆序號皆 2，逐碼位等於輸入。
- **必須不變**：第一筆訊息和順序。
- **預期 Red**：100 個「🙂」被認作超過 100 字。
- **需求依據**：FR-013

#### C72 同訊息並送或遺失後重送只新增一次

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET messages
- **意圖**：防止重試把同一操作記兩次。
- **前置條件**：房內一則。
- **輸入**：B 以鍵 76 送「收到」兩次；分跑並送與先成功但呼叫者遺失回應再送。
- **觀測通道**：兩次回應及兩席 GET。
- **預期輸出**：兩次 200、同收據與序號 2，恰新增一筆 B「收到」。
- **必須不變**：原序號 1 與內容。
- **預期 Red**：重送後清單出現兩筆「收到」。
- **需求依據**：FR-016、FR-012

#### C73 雙席並送各留一筆且正序一致

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET messages
- **意圖**：防止並送為不同訊息重複分配同序號。
- **前置條件**：房內一則。
- **輸入**：A 用鍵 77 送「再見」，B 用鍵 78 送「收到」，同時起始。
- **觀測通道**：兩次回應收據及兩席 GET。
- **預期輸出**：兩次 200，各一筆，集合是兩則原文序號 2、3；同一序號永遠對應同一收據且兩頁排序一致。
- **必須不變**：序號 1「先手」。
- **預期 Red**：兩回應均值為序號 2 或讀不到其中一則。
- **需求依據**：FR-012、FR-016

#### C43M 暫離原席合法發訊不續期

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、members、savedGame、GET messages
- **意圖**：防止暫離玩家透過聊天恢復行棋。
- **前置條件**：HTTP 一手局，B T0+2s 同步；A 維持 T0。
- **輸入**：A 以原 Bearer 在 T0+5s 發「等一下」，鍵 79。
- **觀測通道**：HTTP、savedGame 與 members 首讀，接著 B GET messages。
- **預期輸出**：200，room.status=paused，清單恰一筆 A「等一下」。
- **必須不變**：原盤、兩席時間、棋局 in_progress。
- **預期 Red**：文字已保存但 A.lastSeenAt 被刷新，或 room=playing。
- **需求依據**：FR-009、FR-010、FR-012

#### C61 到期 A 發訊拒絕但應有終局

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members、GET messages
- **意圖**：防止到期者藉發訊寫入房內或避開應有的裁定。
- **前置條件**：原一手局依 HTTP 時限局 X1，無訊息。
- **輸入**：A 用原 Bearer、鍵 81、messageText=「測試期限」，於 T0+30s 發訊。
- **觀測通道**：HTTP；先 savedGame、members，再由 B GET；無額外 sync。
- **預期輸出**：403 RECONNECT_EXPIRED、無快照；首讀 timeout、B 勝、清單空。
- **必須不變**：原手數和雙席 lastSeenAt。
- **預期 Red**：403 但 B 可讀新訊息，或首讀仍 in_progress。
- **需求依據**：FR-010、FR-012、FR-016

#### C62 在線 B 發送與逾時勝同時可見

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members、GET messages
- **意圖**：防止應有逾時勝阻止 B 在終局發訊。
- **前置條件**：HTTP 時限局 X1，一手、無訊息。
- **輸入**：B 在 T0+30s 用原 Bearer、鍵 82、發「仍在線」。
- **觀測通道**：HTTP room、receipt.message；先保存首讀再由 B GET。
- **預期輸出**：200、room.status=finished 與 timeout、B 勝；GET 恰一筆 B 文字同收據。
- **必須不變**：雙席時間及原盤。
- **預期 Red**：403 或回 200 但仍未裁定。
- **需求依據**：FR-010、FR-012、FR-016

#### C63 A 到期 B 暫離時拒絕 A 發訊

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members、GET messages
- **意圖**：防止仍等待對手時讓到期席發訊。
- **前置條件**：HTTP 時限局 X2，一手、無訊息。
- **輸入**：A 在 T0+30s 送「測試期限」、鍵 83。
- **觀測通道**：HTTP、savedGame、members；B GET，無 sync。
- **預期輸出**：403 RECONNECT_EXPIRED；in_progress、無勝者、清單空。
- **必須不變**：原盤和雙席時間。
- **預期 Red**：回拒絕但訊息增一，或過早判 B 勝。
- **需求依據**：FR-010、FR-012、FR-016

#### C64 暫離未到期的 B 發訊不會返回

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members、GET messages
- **意圖**：防止使用聊天誤觸 B 的即時返回裁定。
- **前置條件**：HTTP 時限局 X2，一手、無訊息。
- **輸入**：B 在 T0+30s 用原 Bearer、新鍵 84、發「稍等」。
- **觀測通道**：HTTP room；savedGame、members 再 B GET。
- **預期輸出**：200、room.status=paused、保存 in_progress、無勝者；清單只有 B「稍等」。
- **必須不變**：原盤和雙席時間。
- **預期 Red**：200 但 timeout、B 勝或其 lastSeenAt=T0+30s。
- **需求依據**：FR-010、FR-012、FR-016

#### C65 兩席逾期發訊拒絕並可觀察作廢

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止終局所需的作廢被發訊拒絕遮蔽。
- **前置條件**：HTTP 時限局 X3，一手、無訊息；發訊角色 A／B 分跑。
- **輸入**：角色用原 Bearer、鍵 85、發「測試期限」。
- **觀測通道**：HTTP 全回應；savedGame、members 首讀。
- **預期輸出**：403 RECONNECT_EXPIRED、無快照或訊息；首讀 void、無勝者。
- **必須不變**：原棋步和雙席 lastSeenAt。
- **預期 Red**：403 但保存仍是 in_progress。
- **需求依據**：FR-010、FR-012、FR-016


#### AJ3 兩席交換訊息、訪客受限、原頁重整（C67、C71）

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3、B4、B3／三個獨立頁面的聊天與恢復
- **意圖**：防止原分頁恢復後無法依序看見合法房內訊息。
- **前置條件**：兩頁房間已下 A 欄 1；X 開獨立房外頁，僅知道房碼及原房識別。使用 T0 起算且未到期。
- **輸入**：
  1. A 輸入「先手」，點「傳送」。
  2. B 輸入 `<b>將軍</b>`，點「傳送」。
  3. X 由自己的瀏覽器身分讀取原房 GET messages，並嘗試 POST messageText=「訪客」、鍵 90。
  4. B 重整原頁，A 留在原頁。待 B 的原席恢復後讀兩頁清單。
- **觀測通道**：兩房內頁的聊天清單、字面文字和棋盤回合；X 的完整回應與房外頁可見內容。
- **預期輸出**：
  1. 兩頁各看到小明「先手」一則。
  2. 兩頁第二則為小華，文字節點呈現完整原字串 `<b>將軍</b>`，沒有被詮釋成粗體元素。
  3. 房外讀寫均拒絕，無訊息或房間快照；兩席清單無「訪客」。
  4. B 是原席，兩頁依序看到原兩則、暱稱與文字相同；兩頁仍是一手，B 下一手。
- **必須不變**：原一手、原局、B 的回合；訊息加入不改動先前一則。
- **預期 Red**：B 重整回來清單順序倒轉，或 X 取得房內兩則。
- **需求依據**：FR-012、FR-013、FR-014、FR-015、FR-016、SC-004、SC-005、US3-1、US3-2、US3-3。

#### C69F 聊天欄位顯示對應拒絕

- **類型**：TDD Slice
- **介面／seam**：F4／訊息輸入及提示
- **意圖**：防止無效聊天只失敗而沒有可理解回饋。
- **前置條件**：兩頁房間，A 已送「先手」。
- **輸入**：B 於兩列各輸入兩個空格或 101 個「好」並嘗試「傳送」。
- **觀測通道**：B 聊天輸入區、兩頁清單。
- **預期輸出**：依序顯示「請輸入訊息」及「訊息最多 100 字」。
- **必須不變**：草稿與既有一則；A 的原棋步。
- **預期 Red**：101 字被靜默丟棄或兩列都顯示同一提示。
- **需求依據**：FR-013、US3-2


## NFR 涵蓋

| 需求 | 案例 | 門檻與時機 |
|---|---|---|
| NFR-001、SC-002 | C32 | 一次可直接判定的雙前景頁斷言；確認成功到對手同時見到該手及回合 ≤2000ms，AJ1 能完成後在本機隔離環境量測。無百分位門檻。 |

## 需求涵蓋

| 需求 | 案例 |
|---|---|
| FR-001 | D01–D02、C02、C07、AJ1 |
| FR-002 | C04–C06、C34、C05F |
| FR-003 | D03、C10–C12b、AJ1 |
| FR-004 | C14、AJ1、C31、H00 |
| FR-005 | D04、C14–C19、C22、C24、C39、AJ1、C52–C55 |
| FR-006 | C19、C21、C23、C25–C29、AJ1 |
| FR-007 | C33–C35 |
| FR-008 | C23、C36–C37、C36F、C43S、C56–C60 |
| FR-009 | C39–C42、C43M、AJ2 |
| FR-010 | S00、C39–C43、C46–C65、C79–C80、AJ2 |
| FR-011 | C09、H00、H02、C41、C44–C45、C50、AJ2 |
| FR-012 | C43M、C61–C67、C72–C73、AJ3 |
| FR-013 | C68a–C70、C69F、AJ3 |
| FR-014 | AJ3 |
| FR-015 | D01–D04、C44、C51、C66–C67、C77、C80、AJ2、AJ3 |
| FR-016 | C02、C06–C08、C09、C12a、C13、C20–C23、C35、C38、C45、C52–C65、C68a–C68c、C72、C77–C79、AJ3 |
| FR-017 | C74–C75 |
| FR-018 | C76 |
| NFR-001 | C32 |
| SC-001 | AJ1 |
| SC-002 | C32 |
| SC-003 | C21 |
| SC-004 | C41、C44、C67、AJ2、AJ3 |
| SC-005 | C66、C68a–C68c、AJ3 |
| US1-1～US1-8 | 依序為 AJ1／C07；C04／C05F；D03／C10／C12a／AJ1；C14／C31／C32／AJ1；C15～C19；C19／C25／AJ1；C33–C35；C74–C76 |
| US2-1～US2-4 | 依序為 C36／C36F／C43S；C40／C42S／AJ2；C41／C44／C45／AJ2；C46–C50 各路徑及 AJ2 |
| US3-1～US3-3 | 依序為 C66／C67／AJ3；C68a／C68b／C69a／C69b／C69F／AJ3；AJ3 |
| 跨故事情境 1、2 | 原身分恢復以 C44、C67、AJ3 的已確認資料斷言；授權與競爭以 C06、C07、C13、C20–C23、C35、C38、C68a–C68c、C72、C73、C78 的拒絕或唯一效果斷言 |

只有後端組精確驗 FR-007 的清準備與補席、SC-003 的重疊請求、交易失敗及提交歸因，因畫面無法固定這些觀測時點。FR-014、FR-017、FR-018、SC-001、NFR-001、SC-002 的目標是文字渲染、既有模式的使用者操作或雙頁體驗，由瀏覽器驗證；HTTP 無對應呈現。C31 的快照順序直接在公開前端狀態邊界控制，瀏覽器保留 AJ1 的正常真雙頁同步。

## 風險與未涵蓋

- **HTTP 的寫入歸因**：測試環境能注入 Clock，參考定時器宣告每次完成後間隔 1000ms。凍結或推進 Clock 不證明排程沒有執行。C46H–C50H、C52H–C60H、C61–C65、C79H 保留原 HTTP 身分、拒絕或成功回應及首讀。只有單獨 Store 的相應 S 案能驗呼叫的保存效果；尚缺 HTTP 排程隔離或公開寫入來源證據。C61–C65 無已知等價 Service／Store 發訊入口，其中 C61、C62、C65 的期限裁定無法歸因至發訊請求。
- **等待的儲存狀態**：在 C51 的 X2、C54a／b、C58、C63 等路徑，savedGame 能證明未終局、members 能證明有效席與在線時間；拒絕或無快照後欠缺唯讀公開 room.status。C47 的同步回應、C64 的成功快照與 AJ2 可驗各自可見的等待，不能回查之前的持久狀態。不可用能另行評估期限的 sync 當首次取證。
- **離席與聊天的觀測缺口**：C43S、C36、C57、C59 的已釋出席不在 members 查詢結果，故無法獨立讀其最後時間。C65 的雙到期時缺證據證明有合格的訊息讀者或具名公開訊息 Store，僅保護拒絕回應與作廢首讀；無法獨立驗證當次拒絕後訊息零增量。C61、C63 用仍具資格的 B 唯讀證明各自未新增。
- **資料與接線**：Store 寫入、HTTP、排程接線及 Clock、先手注入尚待實作／執行驗證。C77 以公開 Connections 控制提交前資料存取失敗，代表可復原的落子交易；聊天提交中斷、已提交但 JDBC 回應遺失及真排程接線未有等價隔離證據。C51／C80 驗獨立評估與跨重啟資料，真 HTTP 仍透過返回和可見裁定保護整合結果。Node 與端到端指令有研究來源，參考 package 尚未宣告對應 scripts。
- **既有模式**：同機與人機可測已文件化的入口、輪替及控制。參考沒有可執行舊版及智能對手路徑，C74–C75 不斷言電腦必挑固定欄或完整歷史相容性。
- **其他具體細節**：拒絕訊息若無原文只驗錯誤碼與可理解提示；HTTP 對戰開始、回應到達順序和 NFR 需真瀏覽器驗證。以上均為測試預期，尚未執行。

