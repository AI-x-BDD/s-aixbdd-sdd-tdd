# 四子棋線上雙人對戰測試規劃

Phase 2 步驟 5 首份完整草稿。沿用 [已選案例](selected.md) 的 C01–C88。需求與控制來源為 [規格](project/specs/001-connect-four-online/spec.md)、[系統計畫](project/specs/001-connect-four-online/plan.md)、[技術研究 §2–4](project/specs/001-connect-four-online/research.md)、[技術堆疊](project/specs/001-connect-four-online/techstack.md)、[HTTP 合約](project/specs/001-connect-four-online/contracts/openapi.yaml)、[資料模型](project/specs/001-connect-four-online/data/data-model.dbml) 與 [UI 設計](project/specs/001-connect-four-online/ui/plan.md)。

## 測試範疇

- 納入房間、棋局、續局期限與房內訊息，包含授權、重送、並送、保存及使用者畫面。
- 不納入對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單。依規格 Out of Scope 排除。其餘觀測缺口見「風險與未涵蓋」。

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | UI §3 O1/O5、§4–5 | US1 | 前端雙頁 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | UI §2–5 O2 | US1、US2、US3 | 前端雙頁 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | UI §3 O3、§4–5 | US1、US2、US3 | 前端雙頁 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | UI §3 O4、§4–5 | US3 | 前端雙頁 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | 合約 createRoom、joinRoom、markReady | US1–US3 | 後端與資料存取 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | 合約 playMove、GameSnapshot | US1–US3 | 後端與資料存取 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | 合約 syncRoom、leaveRoom | US1–US3 | 後端與資料存取 |
| B4 | 房內訊息 | 後端（前端 → 後端） | 合約 sendMessage、listMessages | US3 | 後端與資料存取 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | DBML online_rooms、online_room_members、online_operation_receipts | US1–US3 | 後端與資料存取 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | DBML online_games、online_moves | US1–US3 | 後端與資料存取 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | DBML online_room_presence | US1–US3 | 後端與資料存取 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | DBML online_messages | US3 | 後端與資料存取 |

## 測試組

| 測試組 | 層級與工具 | 指令（從專案根執行） |
| --- | --- | --- |
| 後端與資料存取 | JUnit 5、Spring Boot Test、Testcontainers MySQL 8.4，公開 Store 與 HTTP | `mvn -f connect-four/backend/pom.xml verify` |
| 前端雙頁 | Playwright Chromium，公開畫面與 HTTP 邊界 | `npm --prefix connect-four/frontend run test:e2e` |

來源為 research §4。畫面排序案例控制 HTTP 回應交付順序，觀察實際 UI，無需假定已有前端匯出函式。

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
| --- | --- | --- | --- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 先建立准入、棋局與可讀盤面 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 沿用雙席、已確認棋步及原憑證 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 沿用資格、棋局、原頁同步、重啟和期限前提 |

## 測試資料與環境

- **資料庫與服務**：每案及每資料列開始前使用新隔離的 `connect_four_test`，以 Flyway 準備空結構。直接 Store 案透過公開連線來源接資料庫，整案不啟動 HTTP context，同一資料庫無其他寫入者。HTTP 案以隔離 Spring Boot 測試服務執行。雙頁以 8194／5194 規劃的隔離服務與獨立 Chromium 情境執行。重啟案在同一案例保留資料庫、業務時間、分頁與憑證，只關閉並重建 HTTP 服務。以上能力及現況見 research §2–4。
- **時間**：基準 T0=`2026-12-13T00:00:00Z`，除指定時間或本機同步量測外維持固定。直接 Store 案於傳入的 Instant 或 Clock 控制時間。期限矩陣的 T=T0+30 秒。所有時間為 UTC，比對到微秒。HTTP 隔離頁面可以停送請求，服務排程仍可能介入。
- **先手**：直接 ready 測兩種選擇，其餘預設小明先手。期限落子若須由 B 當前，從小明先手先落第 1 手。畫面若無可控接線，以實際開局回應識別先手及後手並將輸入序列套用到該角色。
- **身分與操作**：小明 A、小華 B、小美 C 使用獨立分頁或各自的高熵 Bearer，D 為第四位新訪客。Store 使用對應的 32 位元組 tokenHash，從每案固定於該身分的憑證推得。每個請求的 u1、u2 等為案內不同 UUID，重送同一請求沿用同一 UUID。Store requestHash 與命令、目標及輸入綁定，精確重送沿用原摘要。R、K、G 分別取准入回傳的房間識別、房碼及開局回傳棋局識別。Store 准入要求顯式值時使用案內新 UUID 與測試房碼 K7M4PX。HTTP 房碼不寫死。R2、G2 從獨立的新房及開局取得。
- **首讀**：Store 命令完成後以另一公開連線讀取 `members(R)`、`savedGame(R)` 或 `moves(G)`，依案例指定，先於同步或其他命令。HTTP 有期限案例暫停所有無關請求，發送目標操作後先讀 Store 或合約定義的唯讀 GET。並送以同一釋放點送兩請求並保留兩份回應；有序組先等待首請求完成和指定首讀，才送第二請求。來源 research §3、Store 公開宣告及查詢摘錄。

## 比對方式

- 等於、原值及不變均逐欄比較指定基準；棋盤逐格、棋步依手數、訊息依序號。清單「僅／恰好」同時比成員及筆數，席位比較不計順序。拒絕須無原命令效果；期限裁定按各列另驗。
- 終局的結果、勝方、棋步一起比較；勝方取同房原席 ID，作廢與和局勝方為空。第 r 列自盤底起算；顏色從原席取得。原收據完整比較合約欄位，HTTP 重播也比較原狀態碼。當前快照依案例比較指定欄位。
- 同房新舊快照用同一房間 ID 及遞增 revision 比對。訊息字串逐 Unicode 碼位比對。無資料要求整份對外回應沒有房內內容，並核對現有清單。逾時錯誤只有明文可唯一判定時比細代碼。
- 時間上限比較同一單調時基的毫秒差，顯示門檻包含 2000 ms。並行結果集合按兩份回應與一份持久結果一起比對，不指定贏得競爭的請求。

## US1 與朋友從建房玩到終局

### Seams

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| Store.registerRoom/joinRoom/ready/leave，members 與 savedGame | D1、D2 | 席數、收據、單局、準備與釋位的保存 | HTTP 錯碼、畫面 |
| Store.play，savedGame、moves、members | D1、D2、D3 | 棋步、輪替、結果、操作重播及最後在線保存 | HTTP 路由與 Bearer、欄按鈕 |
| 房間 POST create/join/ready/leave 與 sync | B1、B3 | 原身分、拒絕理由、確認結果及房間回應 | 畫面及確切期限寫入來源 |
| moves POST | B2 | HTTP 轉換、有效資格及各合法性拒絕 | 畫面與其他寫入來源 |
| 模式與入房表單、棋盤、離房按鈕 | F1、F2、F3 | 兩頁一致、控制可見性、舊回應、既有模式與外觀 | 交易寫入者與精確在線紀錄 |

公開宣告見 research §2–4。Service.create/join/ready/play/leave 含授權入口但缺獨立接線證據，保留 HTTP 案。Domain.play 可測重力和勝負，不能證明收據與交易。createRoom/addMember/createGame/addMove 不能單獨證明准入、合法性及收據。

### Fixtures

| Fixture | 內容與公開建立方式 | 最早可用 |
| --- | --- | --- |
| 單席 Store 房 | registerRoom(R,K,A,「小明」,A 雜湊,u1,建房摘要,T0) | US1 D01 之後 |
| 雙席 Store 等候房 | 單席 Store 房，以 joinRoom(K,B,「小華」,B 雜湊,u2,加入摘要,T0) | US1 D02 之後 |
| Store 空局 | 雙席 Store 等候房，以 A、B 雜湊及新操作逐一 ready，固定 A 先手 | US1 D04 之後 |
| Store 一手局 | Store 空局，以 A 的 play 落第 1 手第 1 欄 | US1 D08 之後 |
| Store 六手勝前局 | Store 空局從 A 起依序 play 欄 1,2,1,2,1,2 | US1 D08 之後 |
| HTTP 單席房 | A POST /api/online/rooms，暱稱小明 | US1 B01 之後 |
| HTTP 雙席等候房 | HTTP 單席房，B POST /api/online/rooms/join，body 為 K 與暱稱小華 | US1 B03 之後 |
| HTTP 空局 | HTTP 雙席等候房，A、B 各 POST ready，以回應識別先手與 G | US1 B09 之後 |
| HTTP 一手局 | HTTP 空局，先手 POST moves 以 G、turnNumber 1、columnNumber 1 | US1 B15 之後 |
| 兩個線上頁面 | A、B 在獨立前景頁面選「線上雙人」，小明建房、小華以 K 加入，各按「準備」 | US1 J01 之後 |

### 測試案例

#### D01 建房保存首席（C01）

- **類型**：TDD Slice
- **介面／seam**：D1／Store.registerRoom
- **意圖**：防止建房回傳後第一席缺漏。
- **前置條件**：環境「資料庫與服務」「時間」「身分與操作」
- **輸入**：registerRoom(R,K,A,「小明」,A 雜湊,u1,建房摘要,T0)
- **觀測通道**：命令回傳後首讀 Store.members(R)
- **預期輸出**：回傳 R、K、A；有效席僅 A，暱稱小明，未準備
- **必須不變**：無，初始無房
- **預期 Red**：回傳成功但 members(R) 為空
- **需求依據**：FR-001、FR-015、US1-1

#### D02 加入提交第二席（C04）

- **類型**：TDD Slice
- **介面／seam**：D1／Store.joinRoom
- **意圖**：防止加入後沒有提交第二席。
- **前置條件**：Fixture「單席 Store 房」
- **輸入**：joinRoom(K,B,「小華」,B 雜湊,u2,加入摘要,T0)
- **觀測通道**：命令回傳後首讀 Store.members(R)
- **預期輸出**：回傳 R 與 B；恰好 A、B 兩個不同席位
- **必須不變**：A 的席色與暱稱
- **預期 Red**：回傳 B 但成員仍只有 A
- **需求依據**：FR-001、FR-002、FR-015、US1-1

#### D03 單方準備（C11）

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store.ready
- **意圖**：防止單方準備便開局。
- **前置條件**：Fixture「雙席 Store 等候房」
- **輸入**：ready(R,A 雜湊,u3,準備摘要,T0,固定 A)
- **觀測通道**：命令回傳後首讀 Store.members(R) 及 savedGame(R)
- **預期輸出**：A 已準備，B 未準備，savedGame 為空
- **必須不變**：兩席識別、席色
- **預期 Red**：已有棋局
- **需求依據**：FR-003、US1-3

#### D04 雙方準備只開一盤（C12）

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store.ready
- **意圖**：防止第二席準備後沒有開出指定先手的空盤。
- **前置條件**：Fixture「雙席 Store 等候房」；A 已 ready。每列新房
- **輸入**：B ready(R,B 雜湊,u4,準備摘要,T0,先手來源)。分別指定 A 與 B
- **觀測通道**：命令回傳後首讀 Store.members(R) 及 savedGame(R)
- **預期輸出**：B 已準備；保存一個 G，先手對應指定席，棋步空陣列，結果 in_progress，勝方空
- **必須不變**：原兩席識別與席色
- **預期 Red**：已準備但無 G，或存成另一席先手
- **需求依據**：FR-003、FR-015、US1-3

#### D05 並送及再次準備維持單局（C13）

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store.ready
- **意圖**：防止重複準備建立第二盤。
- **前置條件**：Fixture「雙席 Store 等候房」
- **輸入**：以 A/u3 與 B/u4 並送 ready，均傳 T0 與固定 A。保存 G 後重送 B/u4，再用 B/u5 準備
- **觀測通道**：命令回傳後首讀 Store.members(R)；每次後續 ready 完成後讀 savedGame(R) 並比 G
- **預期輸出**：兩席準備，唯一 G 保存，重播與後續準備仍指向 G
- **必須不變**：首次開出的 G、先手及零手
- **預期 Red**：後續準備回傳另一 G
- **需求依據**：FR-003、FR-016、US1-3

#### D06 離房釋位並清準備（C15）

- **類型**：TDD Slice
- **介面／seam**：D1／Store.leave、joinRoom
- **意圖**：防止等候房離開後沒有清除剩餘席準備。
- **前置條件**：Fixture「雙席 Store 等候房」；A 先準備
- **輸入**：leave(R,B 雜湊,u4,離房摘要,Clock(T0))；首讀後 C 以小美及 u5 呼叫 joinRoom(K,...)
- **觀測通道**：命令回傳後首讀 Store.members(R)；補位回應及再次 members(R)
- **預期輸出**：首讀僅 A 且未準備，補入 C 後恰 A、C，C 取得 B 原席色
- **必須不變**：A 原席與房間 R；前後皆無棋局
- **預期 Red**：離房後 A 仍 ready，或小美無法補席
- **需求依據**：FR-007、US1-7

#### D07 加入重播保留原席（C10）

- **類型**：TDD Slice
- **介面／seam**：D1／Store.joinRoom
- **意圖**：防止重送加入產生第二個會員。
- **前置條件**：Fixture「雙席 Store 等候房」；保留 B/u2 原回應
- **輸入**：再次呼叫原 joinRoom(K,B,「小華」,B 雜湊,u2,加入摘要,T0)
- **觀測通道**：命令回傳後首讀 Store.members(R) 與兩次收據
- **預期輸出**：回原會員 B 及原收據
- **必須不變**：恰 A、B 兩席
- **預期 Red**：重播回新會員或拒絕原操作
- **需求依據**：FR-016

#### D08 合法落子依重力且不續期（C20、C61）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play
- **意圖**：防止合法棋步沒有依重力提交。
- **前置條件**：Fixture「Store 空局」；各列獨立。半滿欄先合法落欄 3,3,3；所有棋步固定 T0
- **輸入**：A 第 1 手欄 1；A 第 1 手欄 7；半滿列由 B 第 4 手欄 3。各呼叫 play(R,當前席雜湊,新 UUID,落子摘要,G,手,欄,T0+1 秒)
- **觀測通道**：命令回傳後首讀 Store.savedGame(R)、moves(G)、members(R)及回傳的棋局
- **預期輸出**：各落於 (欄,列)=(1,1)、(7,1)、(3,4)；存一手、仍進行中且輪至對方
- **必須不變**：已有棋步前綴；兩席 lastSeenAt 均等於 T0
- **預期 Red**：第 4 手落在第 3 欄第 1 列，或 members 讀到 T0+1 秒
- **需求依據**：FR-004、FR-005、FR-010、FR-015、US1-4

#### D09 同識別並送重播一手（C21）

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store.play
- **意圖**：防止同一操作被提交兩手。
- **前置條件**：Fixture「Store 空局」
- **輸入**：A 的兩份 play(R,A 雜湊,u5,同摘要,G,1,1,T0) 並送
- **觀測通道**：命令回傳後首讀 Store.savedGame(R) 與 moves(G)及兩份收據
- **預期輸出**：原棋步與收據相同；持久棋步僅 (1,1)，下回合 B
- **必須不變**：棋局 G 及先手 A
- **預期 Red**：棋步兩筆或第二份回應不是原收據
- **需求依據**：FR-005、FR-016、SC-003

#### D10 不同識別搶同一手（C22）

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store.play
- **意圖**：防止相同手數的兩個操作皆成功。
- **前置條件**：Fixture「Store 空局」
- **輸入**：A 以 u5 欄 1 與 u6 欄 7 並送，兩者均 G、手 1、T0，摘要各異
- **觀測通道**：命令回傳後首讀 Store.savedGame(R) 與 moves(G)及回傳
- **預期輸出**：恰一操作成功，保存該回應的欄及一手，輪至 B
- **必須不變**：棋局 G 及先手 A
- **預期 Red**：兩操作均成功
- **需求依據**：FR-005、FR-016、SC-003

#### D11 四向連四（C30）

- **類型**：TDD Slice
- **介面／seam**：D2／Store.play
- **意圖**：防止末手使用錯誤的終局規則。
- **前置條件**：Fixture「Store 空局」；每資料列用同序列前 n−1 欄合法 play，首讀確認尚為 in_progress
- **輸入**：欄序列 直：1,2,1,2,1,2,1（第 7 手列 4）；橫：2,1,3,2,5,2,4（第 7 手列 1）；升斜：6,4,3,6,3,5,2,3,4,3,4,5,7,5,5（第 15 手列 4）；降斜：6,4,3,6,3,5,2,3,4,3,4,5,7,5,1,4,1,3（第 18 手列 5）。由當前席傳 G、該列末手 n、最後欄及 T0
- **觀測通道**：命令回傳後首讀 Store.savedGame(R) 與 moves(G)及回應
- **預期輸出**：完整保留 n 手；connect_four；直、橫、升斜為 A 勝，降斜為 B 勝；回應無下一手及行棋者
- **必須不變**：首 n−1 手及先手
- **預期 Red**：降斜最後一手後仍是 in_progress
- **需求依據**：FR-006、FR-015、US1-6

#### D12 無線滿盤判和（C31）

- **類型**：TDD Slice
- **介面／seam**：D2／Store.play
- **意圖**：防止末手使用錯誤的終局規則。
- **前置條件**：Fixture「Store 空局」；每資料列用同序列前 n−1 欄合法 play，首讀確認尚為 in_progress
- **輸入**：欄序列 4,3,5,5,6,1,4,7,6,1,2,2,2,3,5,2,5,1,1,1,5,5,2,7,3,3,6,3,2,3,1,4,7,4,4,6,6,7,4,7,6,7。由當前席傳 G、該列末手 n、最後欄及 T0
- **觀測通道**：命令回傳後首讀 Store.savedGame(R) 與 moves(G)及回應
- **預期輸出**：完整保留 n 手；第 42 手欄 7 列 6，draw，勝方空；回應無下一手及行棋者
- **必須不變**：首 n−1 手及先手
- **預期 Red**：滿盤仍 in_progress
- **需求依據**：FR-006、FR-015、US1-6

#### D13 末格連四優先（C32）

- **類型**：TDD Slice
- **介面／seam**：D2／Store.play
- **意圖**：防止末手使用錯誤的終局規則。
- **前置條件**：Fixture「Store 空局」；每資料列用同序列前 n−1 欄合法 play，首讀確認尚為 in_progress
- **輸入**：欄序列 4,6,7,3,6,5,7,1,4,3,2,5,2,2,4,5,6,2,6,6,3,1,7,6,3,2,3,1,1,7,7,3,5,4,7,1,1,4,4,5,5,2。由當前席傳 G、該列末手 n、最後欄及 T0
- **觀測通道**：命令回傳後首讀 Store.savedGame(R) 與 moves(G)及回應
- **預期輸出**：完整保留 n 手；第 42 手欄 2 列 6，connect_four，B 勝；回應無下一手及行棋者
- **必須不變**：首 n−1 手及先手
- **預期 Red**：第 42 手保存 draw
- **需求依據**：FR-006、FR-015、US1-6

#### B01 訪客建房回傳房碼（C01）

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止建房缺少可分享的房碼。
- **前置條件**：環境「資料庫與服務」「時間」「身分與操作」
- **輸入**：A 送 `{"operationId":"u1","nickname":"小明"}`
- **觀測通道**：HTTP 回應；命令回傳後首讀 Store.members(R)
- **預期輸出**：201，room.code 為非空系統產值，members 僅小明，youMemberId 為 A
- **必須不變**：無，初始無房
- **預期 Red**：201 但 room.code 空
- **需求依據**：FR-001、FR-015、US1-1

#### B02 建房遺失回應或並送仍同一房（C02）

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止建房重送分配另一房。
- **前置條件**：環境「資料庫與服務」「時間」「身分與操作」
- **輸入**：A 用 `{"operationId":"u1","nickname":"小明"}`。一列同時送兩次；另一列第一次完成後不交付給發送頁，再送同請求
- **觀測通道**：HTTP 回應；按回傳 R 讀 members
- **預期輸出**：兩次 201 且同一 R、K、A 及收據，僅一個 A 席
- **必須不變**：第一次建立的 R、K、A
- **預期 Red**：重送回另一 K
- **需求依據**：FR-001、FR-016

#### B03 用房碼加入（C04）

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止加入者被分到別房。
- **前置條件**：Fixture「HTTP 單席房」
- **輸入**：B 送 `{"operationId":"u2","nickname":"小華","code":"K"}`
- **觀測通道**：HTTP 回應；命令回傳後首讀 Store.members(R)
- **預期輸出**：201，同 R 及 K，B 識別與 A 不同且兩席皆可見
- **必須不變**：A 原席
- **預期 Red**：201 但 R 不同
- **需求依據**：FR-001、FR-002、US1-1

#### B04 建房拒純空白暱稱（C03）

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止建房拒純空白暱稱的行為偏離。
- **前置條件**：環境「資料庫與服務」「時間」「身分與操作」
- **輸入**：A 送 `{"operationId":"u1","nickname":"  "}`
- **觀測通道**：HTTP 回應
- **預期輸出**：400 INVALID_NICKNAME
- **必須不變**：無，初始無房
- **預期 Red**：收到非預期的 成功回應
- **需求依據**：FR-001

#### B05 加入拒空房碼（C03）

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止加入拒空房碼的行為偏離。
- **前置條件**：Fixture「HTTP 單席房」
- **輸入**：B 送 `{"operationId":"u2","nickname":"小華","code":""}`
- **觀測通道**：HTTP 回應；首讀 members、savedGame
- **預期輸出**：400，拒絕缺少房碼
- **必須不變**：R 僅原 A
- **預期 Red**：收到非預期的 成功回應
- **需求依據**：FR-001

#### B06 未分配房碼拒絕（C05）

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止未分配房碼拒絕的行為偏離。
- **前置條件**：環境「資料庫與服務」「時間」「身分與操作」
- **輸入**：C 送 `{"operationId":"u1","nickname":"小美","code":"ABSENT"}`
- **觀測通道**：HTTP 回應
- **預期輸出**：404 ROOM_NOT_FOUND
- **必須不變**：無，空資料庫
- **預期 Red**：收到非預期的 成功回應
- **需求依據**：FR-002、US1-2

#### B07 等候房滿拒絕（C06）

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止等候房滿拒絕的行為偏離。
- **前置條件**：Fixture「HTTP 雙席等候房」
- **輸入**：C 送 `{"operationId":"u3","nickname":"小美","code":"K"}`
- **觀測通道**：HTTP 回應；首讀 members、savedGame
- **預期輸出**：409 ROOM_FULL
- **必須不變**：原 A、B 席位
- **預期 Red**：收到非預期的 成功回應
- **需求依據**：FR-002、FR-016、US1-2

#### B08 同憑證新操作不得再占席（C08）

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止同憑證新操作不得再占席的行為偏離。
- **前置條件**：Fixture「HTTP 單席房」
- **輸入**：A 送 `{"operationId":"u2","nickname":"小明","code":"K"}`
- **觀測通道**：HTTP 回應；首讀 members、savedGame
- **預期輸出**：409 ALREADY_JOINED
- **必須不變**：僅 A 原席
- **預期 Red**：收到非預期的 成功回應
- **需求依據**：FR-002、FR-016

#### B09 HTTP 開局回傳一致空盤（C12）

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止HTTP 開局回傳一致空盤的行為偏離。
- **前置條件**：Fixture「HTTP 雙席等候房」；A 先準備
- **輸入**：B 送 `{"operationId":"u4"}`
- **觀測通道**：HTTP 回應；首讀 members、savedGame
- **預期輸出**：200，playing； game.id=G，board 是 6×7 空格，moveCount=0，turnNumber=1，currentMemberId=firstMemberId 且屬原雙席
- **必須不變**：A、B 原席
- **預期 Red**：收到非預期的 200 且 game 為空
- **需求依據**：FR-003、US1-3

#### B10 開局後拒絕加入（C07）

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止開局後拒絕加入的行為偏離。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：C 送 `{"operationId":"u5","nickname":"小美","code":"K"}`
- **觀測通道**：HTTP 回應；首讀 members、savedGame
- **預期輸出**：409 ROOM_UNAVAILABLE
- **必須不變**：G 及原雙席
- **預期 Red**：收到非預期的 成功回應
- **需求依據**：FR-002、FR-016、US1-2

#### B11 房外不能準備（C14）

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止房外不能準備的行為偏離。
- **前置條件**：Fixture「HTTP 雙席等候房」
- **輸入**：C 送 `{"operationId":"u3"}`
- **觀測通道**：HTTP 回應；首讀 members、savedGame
- **預期輸出**：403 ROOM_FORBIDDEN
- **必須不變**：A、B 皆未準備，無棋局
- **預期 Red**：收到非預期的 成功回應
- **需求依據**：FR-003、FR-016

#### B12 房外不能離房（C18）

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止房外不能離房的行為偏離。
- **前置條件**：Fixture「HTTP 雙席等候房」
- **輸入**：C 送 `{"operationId":"u3"}`
- **觀測通道**：HTTP 回應；首讀 members、savedGame
- **預期輸出**：403 ROOM_FORBIDDEN
- **必須不變**：A、B 皆有效且未準備
- **預期 Red**：收到非預期的 成功回應
- **需求依據**：FR-007、FR-016

#### B13 兩訪客搶同一空席（C09）

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止兩位訪客都加入最後空席。
- **前置條件**：Fixture「HTTP 單席房」
- **輸入**：B 送 `{"operationId":"u2","nickname":"小華","code":"K"}`，C 送 `{"operationId":"u3","nickname":"小美","code":"K"}`，並送
- **觀測通道**：HTTP 回應；命令回傳後首讀 Store.members(R)
- **預期輸出**：一個 201 與一個 409 ROOM_FULL，有效席僅 A 與成功者
- **必須不變**：A 原席
- **預期 Red**：兩個 201
- **需求依據**：FR-002、FR-016、US1-2

#### B14 最後席離房後重播與房碼停用（C16、C17）

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`；B1／`POST /api/online/rooms/join`
- **意圖**：防止閉房重播仍暴露原房快照。
- **前置條件**：Fixture「HTTP 單席房」
- **輸入**：A 離房 `{"operationId":"u2"}`。完成後以相同身分重播，再由 C 以 `{"operationId":"u3","nickname":"小美","code":"K"}` 加入原 K
- **觀測通道**：HTTP 回應；members(R)
- **預期輸出**：首次及重播 200，原收據相同且重播 room=null；C 得 404 ROOM_NOT_FOUND，無有效席
- **必須不變**：首次離房收據
- **預期 Red**：重播帶房間快照，或舊 K 可加入
- **需求依據**：FR-002、FR-007、FR-016、US1-2、US1-7

#### B15 HTTP 合法手回傳實際落點（C20）

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止HTTP 將合法棋步回傳為錯誤盤面。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：先手 送 `{"operationId":"u5","gameId":"G","turnNumber":1,"columnNumber":1}`
- **觀測通道**：HTTP 回應；命令回傳後首讀 Store.savedGame(R) 與 moves(G)
- **預期輸出**：200，receipt.move 為第 1 手欄 1 列 1、先手席；moveCount=1，currentMemberId 為後手，turnNumber=2
- **必須不變**：G 與兩原席
- **預期 Red**：回應顯示第 2 列或未換手
- **需求依據**：FR-004、FR-005、FR-015、US1-4

#### B16 非當前席落子遭拒（C23）

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止拒絕條件下仍新增棋步。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：後手 送 `{"operationId":"u5","gameId":"G","turnNumber":1,"columnNumber":1}`
- **觀測通道**：HTTP 回應；首讀 savedGame(R)，有 G 時另讀 moves(G)
- **預期輸出**：409 WRONG_TURN
- **必須不變**：零手及進行中
- **預期 Red**：回 200 且 savedGame 多一手
- **需求依據**：FR-005、FR-016、US1-5

#### B17 舊手數落子遭拒（C24）

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止拒絕條件下仍新增棋步。
- **前置條件**：Fixture「HTTP 一手局」
- **輸入**：後手 送 `{"operationId":"u6","gameId":"G","turnNumber":1,"columnNumber":2}`
- **觀測通道**：HTTP 回應；首讀 savedGame(R)，有 G 時另讀 moves(G)
- **預期輸出**：409 STALE_TURN
- **必須不變**：原一手及進行中
- **預期 Red**：回 200 且 savedGame 多一手
- **需求依據**：FR-005、FR-016、US1-5

#### B18 其他棋局落子遭拒（C24）

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止拒絕條件下仍新增棋步。
- **前置條件**：Fixture「HTTP 空局」；另房合法開局取得 G2
- **輸入**：先手 送 `{"operationId":"u5","gameId":"G2","turnNumber":1,"columnNumber":2}`
- **觀測通道**：HTTP 回應；首讀 savedGame(R)，有 G 時另讀 moves(G)
- **預期輸出**：409 STALE_TURN
- **必須不變**：兩盤原棋步及結果
- **預期 Red**：回 200 且 savedGame 多一手
- **需求依據**：FR-005、FR-016、US1-5

#### B19 滿欄落子遭拒（C25）

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止拒絕條件下仍新增棋步。
- **前置條件**：Fixture「HTTP 空局」；前六手輪流落欄 3
- **輸入**：先手 送 `{"operationId":"u11","gameId":"G","turnNumber":7,"columnNumber":3}`
- **觀測通道**：HTTP 回應；首讀 savedGame(R)，有 G 時另讀 moves(G)
- **預期輸出**：409 COLUMN_FULL
- **必須不變**：六手及進行中
- **預期 Red**：回 200 且 savedGame 多一手
- **需求依據**：FR-005、FR-016、US1-5

#### B20 越界落子遭拒（C26）

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止拒絕條件下仍新增棋步。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：先手 送 `{"operationId":"u5","gameId":"G","turnNumber":1,"columnNumber":8}`
- **觀測通道**：HTTP 回應；首讀 savedGame(R)，有 G 時另讀 moves(G)
- **預期輸出**：欄 8 遭 400 拒絕
- **必須不變**：零手及進行中
- **預期 Red**：回 200 且 savedGame 多一手
- **需求依據**：FR-005、FR-016、US1-5

#### B21 已終局落子遭拒（C27）

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止拒絕條件下仍新增棋步。
- **前置條件**：Fixture「HTTP 空局」；合法棋步欄 1,2,1,2,1,2,1，以先手連四
- **輸入**：後手 送 `{"operationId":"u12","gameId":"G","turnNumber":8,"columnNumber":3}`
- **觀測通道**：HTTP 回應；首讀 savedGame(R)，有 G 時另讀 moves(G)
- **預期輸出**：409 GAME_FINISHED
- **必須不變**：七手及原連四勝方
- **預期 Red**：回 200 且 savedGame 多一手
- **需求依據**：FR-005、FR-016、US1-5

#### B22 未開局落子遭拒（C28）

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止拒絕條件下仍新增棋步。
- **前置條件**：Fixture「HTTP 雙席等候房」
- **輸入**：A 送 `{"operationId":"u3","gameId":"00000000-0000-4000-8000-000000000001","turnNumber":1,"columnNumber":1}`
- **觀測通道**：HTTP 回應；首讀 savedGame(R)，有 G 時另讀 moves(G)
- **預期輸出**：409 GAME_UNAVAILABLE
- **必須不變**：無棋局且原雙席
- **預期 Red**：回 200 且 savedGame 多一手
- **需求依據**：FR-005、FR-016、US1-5

#### B23 房外行棋落子遭拒（C29）

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止拒絕條件下仍新增棋步。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：C 送 `{"operationId":"u5","gameId":"G","turnNumber":1,"columnNumber":1}`
- **觀測通道**：HTTP 回應；首讀 savedGame(R)，有 G 時另讀 moves(G)
- **預期輸出**：403 ROOM_FORBIDDEN
- **必須不變**：零手及進行中
- **預期 Red**：回 200 且 savedGame 多一手
- **需求依據**：FR-005、FR-016、US1-5

#### B24 同操作識別改輸入遭拒（C19）

- **類型**：TDD Slice
- **介面／seam**：B1、B3／建房、ready、leave
- **意圖**：防止原憑證用相同識別執行不同請求。
- **前置條件**：環境「資料庫與服務」「時間」「身分與操作」
- **輸入**：A 先 POST 建房 `{"operationId":"u1","nickname":"小明"}`，再以 `{"operationId":"u1","nickname":"小華"}` POST 建房
- **觀測通道**：HTTP 回應；首讀各受影響 R 的 members，最後重播首請求
- **預期輸出**：後筆 409 OPERATION_CONFLICT；首請求原收據可重播
- **必須不變**：首筆房間、暱稱與準備狀態；改目標列 R2 的 A 未準備
- **預期 Red**：後筆得到成功並改變首筆或其他房
- **需求依據**：FR-016

#### B25 同操作識別改動作遭拒（C19）

- **類型**：TDD Slice
- **介面／seam**：B1、B3／建房、ready、leave
- **意圖**：防止原憑證用相同識別執行不同請求。
- **前置條件**：Fixture「HTTP 單席房」
- **輸入**：A 先 POST ready `{"operationId":"u2"}`，再 POST leave `{"operationId":"u2"}`
- **觀測通道**：HTTP 回應；首讀各受影響 R 的 members，最後重播首請求
- **預期輸出**：後筆 409 OPERATION_CONFLICT；首請求原收據可重播
- **必須不變**：首筆房間、暱稱與準備狀態；改目標列 R2 的 A 未準備
- **預期 Red**：後筆得到成功並改變首筆或其他房
- **需求依據**：FR-016

#### B26 同操作識別改目標遭拒（C19）

- **類型**：TDD Slice
- **介面／seam**：B1、B3／建房、ready、leave
- **意圖**：防止原憑證用相同識別執行不同請求。
- **前置條件**：Fixture「HTTP 單席房」；B 建 R2，A 以新操作加入 R2
- **輸入**：A 先在 R POST ready `{"operationId":"u7"}`，再在 R2 POST ready `{"operationId":"u7"}`
- **觀測通道**：HTTP 回應；首讀各受影響 R 的 members，最後重播首請求
- **預期輸出**：後筆 409 OPERATION_CONFLICT；首請求原收據可重播
- **必須不變**：首筆房間、暱稱與準備狀態；改目標列 R2 的 A 未準備
- **預期 Red**：後筆得到成功並改變首筆或其他房
- **需求依據**：FR-016

#### J01 雙頁七手直連四（C33）

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／模式、等候、棋盤
- **意圖**：防止兩頁無法完成同一場七手棋局。
- **前置條件**：環境「資料庫與服務」「時間」「身分與操作」；兩個新瀏覽情境
- **輸入**：
  1. A 選「線上雙人」，暱稱輸入小明，按「建立房間」。
  2. B 選「線上雙人」，輸入小華及 A 畫面的房碼，按「加入房間」。
  3. A 按「準備」，B 再按「準備」，保留同房開局回應。
  4. 從畫面指示的先手起交替點欄 1、2、1、2、1、2，逐手確認。
  5. 先手點欄 1 完成第 7 手。
- **觀測通道**：兩頁房碼、席位、棋盤、控制狀態與狀態文字；開局及落子 HTTP 回應
- **預期輸出**：
  1. A 看到房碼及小明一席。
  2. 兩頁同一房碼且各辨識小明、小華的原席。
  3. 兩頁同一 G、同一先手及空盤，僅先手可落子。
  4. 每手兩頁盤面、手數及回合同步；第 6 手後兩欄底部各有三顆，僅先手可動。
  5. 兩頁第 7 手一致，先手在欄 1 直連四獲勝，兩頁鎖盤。
- **必須不變**：同一房碼、G 與兩原席；每次確認棋步的既有前綴
- **預期 Red**：兩頁勝方不同，或終局其中一頁仍可落子
- **需求依據**：FR-001、FR-003、FR-004、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### F01 空白暱稱提示（C03）

- **類型**：TDD Slice
- **介面／seam**：F1／房間表單
- **意圖**：防止欄位缺漏時沒有對應提示。
- **前置條件**：環境「資料庫與服務」「時間」「身分與操作」；開啟「線上雙人」
- **輸入**：輸入兩個空格，按「建立房間」
- **觀測通道**：畫面欄位提示
- **預期輸出**：「請輸入暱稱」
- **必須不變**：仍在入房表單
- **預期 Red**：送出後沒有欄位提示
- **需求依據**：FR-001

#### F02 空房碼提示（C03）

- **類型**：TDD Slice
- **介面／seam**：F1／房間表單
- **意圖**：防止欄位缺漏時沒有對應提示。
- **前置條件**：環境「資料庫與服務」「時間」「身分與操作」；開啟「線上雙人」
- **輸入**：暱稱輸入小華，房碼清空，按「加入房間」
- **觀測通道**：畫面欄位提示
- **預期輸出**：「請輸入房碼」
- **必須不變**：仍在入房表單
- **預期 Red**：點加入後沒有房碼提示
- **需求依據**：FR-001

#### F03 同房舊版晚到（C34）

- **類型**：TDD Slice
- **介面／seam**：F2／畫面接收 B3 快照
- **意圖**：防止晚到快照覆寫目前盤面。
- **前置條件**：Fixture「兩個線上頁面」；欄 1 第 1 手前保留同房空盤同步回應
- **輸入**：先讓頁面收到第 1 手後合法同步，再交付之前的空盤回應
- **觀測通道**：目標頁的房碼、盤面、手數、回合及欄位可用性
- **預期輸出**：維持新狀態：一手，新棋子的欄位依前置操作，輪到該局後手
- **必須不變**：顯示的房間、棋盤、手數、當前席
- **預期 Red**：回到舊房或呈現 0 手
- **需求依據**：FR-004、US1-4

#### F04 舊房快照晚到（C35）

- **類型**：TDD Slice
- **介面／seam**：F2／畫面接收 B3 快照
- **意圖**：防止晚到快照覆寫目前盤面。
- **前置條件**：Fixture「兩個線上頁面」；保留舊房 R1 的同步回應，A 離開並由模式選單建立 R2，小美加入，雙方準備後先手落欄 7
- **輸入**：顯示 R2 第 1 手後，再交付 R1 的回應
- **觀測通道**：目標頁的房碼、盤面、手數、回合及欄位可用性
- **預期輸出**：維持新狀態：一手，新棋子的欄位依前置操作，輪到該局後手
- **必須不變**：顯示的房間、棋盤、手數、當前席
- **預期 Red**：回到舊房或呈現 0 手
- **需求依據**：FR-004、US1-4

#### F05 同機模式仍可對戰（C36）

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止既有模式入口無法完成一回合。
- **前置條件**：環境「資料庫與服務」「時間」「身分與操作」；首頁
- **輸入**：選「同機雙人」，在棋盤按第 1 欄
- **觀測通道**：可見棋盤、玩家與回合
- **預期輸出**：欄 1 落一顆紅棋，交給黃方行棋
- **必須不變**：模式仍是同機雙人
- **預期 Red**：落子後沒有換黃方
- **需求依據**：FR-017、US1-8

#### F06 人機模式仍可對戰（C36）

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止既有模式入口無法完成一回合。
- **前置條件**：環境「資料庫與服務」「時間」「身分與操作」；首頁
- **輸入**：選「人機對戰」，在棋盤按第 1 欄
- **觀測通道**：可見棋盤、玩家與回合
- **預期輸出**：玩家棋落欄 1；電腦走棋期間欄控制停用，電腦在合法空格回一手
- **必須不變**：模式仍是人機對戰
- **預期 Red**：玩家落子後電腦不走棋
- **需求依據**：FR-017、US1-8

#### F07 線上棋盤配色及字體（C37）

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上房與棋盤
- **意圖**：防止線上樣式偏離 UI 規劃。
- **前置條件**：Fixture「兩個線上頁面」
- **輸入**：先手按欄 1，後手按欄 2，觀察有兩色棋的畫面
- **觀測通道**：畫面背景、棋子、字體計算樣式
- **預期輸出**：背景 #0B1630，紅棋 #F76472、黃棋 #FFD15C；字體為 system-ui, -apple-system, BlinkMacSystemFont, sans-serif
- **必須不變**：兩人原席與房碼
- **預期 Red**：棋色與指定色碼不同
- **需求依據**：FR-018、US1-8

#### F08 對手兩秒內看見確認棋步（C38）

- **類型**：TDD Slice
- **介面／seam**：F2／前景雙頁與 B2 確認
- **意圖**：防止已確認棋步超過 2 秒仍未到達對手。
- **前置條件**：Fixture「兩個線上頁面」；本機均連線、前景且無額外延遲，停用傳輸順序控制
- **輸入**：先手按欄 1 共一次，以送方落子成功回應到達為起點
- **觀測通道**：同一單調時基；對手頁欄 1 底格、第 1 手及「輪到你了」首次皆可見時刻
- **預期輸出**：在成功確認後 2000 ms 內見到相同棋步及新回合
- **必須不變**：房間、棋局與席位
- **預期 Red**：超過 2000 ms 尚有一項未顯示
- **需求依據**：FR-004、NFR-001、SC-002、US1-4

## US2 離線後在期限內續局

### Seams

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| Store.sync/assessRooms/play/leave；savedGame/moves/members 首讀 | D1、D2、D3 | 時限、勝方、棋步和續期是否提交，以及隔離後的命令歸因 | HTTP Bearer、排程接線、公開首讀未回傳的房間狀態 |
| B2 moves、B3 sync/leave | B2、B3 | 原身分、回應、實際路由下的結果及操作限制 | 無獨立排程控制時，HTTP 保存是由誰完成 |
| 離房確認、等待重連、同頁重整 | F2、F3 | 顯示結果、鎖盤、原頁續局 | 交易內時間寫入與定時處理歸因 |

公開 Store 可在沒有 HTTP context 時執行同一房間交易；Service.play/leave/sync 的授權宣告可確認，獨立啟動和隔離排程的證據欠缺。Domain.evaluate/checkIn/resign/finish 是純規則替代入口，不能證明提交及 HTTP 授權。HTTP 期間可能另寫的是定時評估、其他同步、落子、離房、聊天。Store 的三個讀取不改寫結果。見 research §3 及合約 info。

### Fixtures

| Fixture | 內容與公開建立方式 | 最早可用 |
| --- | --- | --- |
| Store 期限局 | Store 空局或 Store 一手局，於 T0 記錄雙席時間。需要 B 最近在線時，以 B 的 Store.sync 設 T0+26 秒；需要 B 仍可回時，以 B 的 Store.sync 設 T0+10 秒。同案只取一種 B 基準，首讀 members 確認。A 保持 T0。 | US2 D22 之後；D22 先直接建立並驗證 |
| HTTP 期限局 | HTTP 空局，將實際先手映射為 A、後手映射為 B；一手列由 A 下欄 1，空局列保留零手。停兩頁續期後，以 B 的 POST sync 設 T0+26 或 T0+10 秒，取明定的一種。A 保持 T0。 | US2 B31 之後 |
| 一手雙頁局 | 「兩個線上頁面」先手 A 按欄 1，確認雙頁一手、B 當前，記錄兩席 T0 與原頁身分 | US2 第一案開始，建立 seam 已於 US1 J01 驗證 |

### 測試案例

#### D20 合資格離房判認輸（C39、C67）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.leave
- **意圖**：防止離房沒有保存認輸終局。
- **前置條件**：Fixture「Store 一手局」；兩列分別維持雙席 T0 於 T0+1 秒，或在 T0+5 秒由 B 先同步使房暫停且 A 仍有資格
- **輸入**：leave(R,A 雜湊,u6,離房摘要,指定 Clock)
- **觀測通道**：命令回傳後首讀 Store.savedGame(R)、moves(G)、members(R)及回傳
- **預期輸出**：保存 resignation、B 勝；有效席僅 B，盤面鎖定
- **必須不變**：原一手、G、B 在送出前的 lastSeenAt
- **預期 Red**：A 已離房但棋局仍 in_progress
- **需求依據**：FR-008、FR-010、FR-015、US2-1

#### D21 已確定連四不改判（C40、C54）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.leave；D2、D3／Store.sync；D2、D3／Store.assessRooms
- **意圖**：防止後續操作改寫既定終局。
- **前置條件**：Fixture「Store 六手勝前局」；A 以欄 1 完成第 7 手，首讀連四。各資料列獨立
- **輸入**：分別執行 A 於 T0+1 秒 leave，Clock(T0+31 秒) assessRooms，或 A 於 T0+31 秒 sync
- **觀測通道**：命令回傳後首讀 Store.savedGame(R)、moves(G)、members(R)及可得回傳
- **預期輸出**：D2 仍 connect_four、A 勝、七手；逾期 sync 僅讀既定終局且不續期
- **必須不變**：七手前綴、勝方、結果；仍有效席位的原 lastSeenAt
- **預期 Red**：評估後讀到 void，或逾期 A 時間被刷新
- **需求依據**：FR-006、FR-008、FR-010、FR-015、FR-016、US2-4

#### D22 未滿五秒可行棋（C42）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync
- **意圖**：防止提前將對手視為暫離。
- **前置條件**：Fixture「Store 一手局」；A、B 均 T0
- **輸入**：sync(R,B 雜湊,Clock(T0+4.999999 秒))
- **觀測通道**：命令回傳後首讀 Store.savedGame(R)、moves(G)、members(R)及 Membership.room
- **預期輸出**：playing、B 仍當前；B lastSeenAt 為 T0+4.999999 秒
- **必須不變**：一手、先手與 A 的 T0
- **預期 Red**：room.status=paused
- **需求依據**：FR-009、FR-010

#### D23 五秒當下拒絕合法手（C43）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play
- **意圖**：防止已達暫離門檻仍接受落子。
- **前置條件**：Fixture「Store 一手局」；A、B 原時間 T0，沒有先同步或評估
- **輸入**：play(R,B 雜湊,u6,落子摘要,G,2,2,T0+5 秒)
- **觀測通道**：命令回傳後首讀 Store.savedGame(R)、moves(G)、members(R)及 Store 拒絕／可用的房間回傳
- **預期輸出**：B 的第 2 手被拒；命令若回傳房間快照，其狀態為 paused
- **必須不變**：G、原一手、結果 in_progress、兩席 T0
- **預期 Red**：第 2 手保存到 moves(G)
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### D24 定時評估五秒暫停（C44）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.assessRooms
- **意圖**：防止公開評估漏處理五秒暫離。
- **前置條件**：Fixture「Store 一手局」；B 於 T0+1 秒先 sync，A 仍 T0
- **輸入**：assessRooms(Clock(T0+5 秒))
- **觀測通道**：命令回傳後首讀 Store.savedGame(R)、moves(G)、members(R)；D2/D3 首讀後才由 B 在同一時點同步讀房態
- **預期輸出**：首讀一手與 in_progress；後續顯示 paused、原 B 回合。暫停寫入歸因見風險
- **必須不變**：首讀兩席原 lastSeenAt 與一手
- **預期 Red**：首讀讀到終局，或後續 B 看到 playing
- **需求依據**：FR-009、FR-010、US2-2

#### D25 恰五秒原席返回（C45）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync
- **意圖**：防止暫離門檻被當成失去資格。
- **前置條件**：Fixture「Store 一手局」；B 於 T0+1 秒 sync；A 保持 T0
- **輸入**：A 用 sync(R,A 雜湊,Clock(T0+5 秒))
- **觀測通道**：命令回傳後首讀 Store.savedGame(R)、moves(G)、members(R)及 Membership.room
- **預期輸出**：playing，A lastSeenAt 為 T0+5 秒，B 仍當前
- **必須不變**：舊棋步及 B 的 T0+1 秒
- **預期 Red**：A 無法續期且房間保持暫停
- **需求依據**：FR-009、FR-010、US2-3

#### D26 期限前一微秒返回（C46）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync
- **意圖**：防止提早使原席位過期。
- **前置條件**：Fixture「Store 期限局」的一手局，B 原時間 T0+26 秒
- **輸入**：A 呼叫 sync(R,A 雜湊,Clock(T0+29.999999 秒))
- **觀測通道**：命令回傳後首讀 Store.savedGame(R)、moves(G)、members(R)及回傳
- **預期輸出**：playing，A 的原席續期至 T0+29.999999 秒；B 仍可下第 2 手
- **必須不變**：G、原一手及 B 時間
- **預期 Red**：A 被標為到期且原時間未更新
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### D27 返回後仍等另一暫離席（C48）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync
- **意圖**：防止單席返回就錯誤解鎖棋盤。
- **前置條件**：Fixture「Store 一手局」；A、B 均最後於 T0 在線
- **輸入**：sync(R,A 雜湊,Clock(T0+10 秒))
- **觀測通道**：命令回傳後首讀 Store.savedGame(R)、moves(G)、members(R)及回傳
- **預期輸出**：paused；A 續期至 T0+10 秒，B 仍 away
- **必須不變**：G、原一手、B 的 T0
- **預期 Red**：A 一同步就回 playing
- **需求依據**：FR-009、FR-010、US2-4

#### D28 過期方同步讀在線對手勝（C49）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync
- **意圖**：防止同步按已變更的時間判定資格。
- **前置條件**：Fixture「Store 期限局」的一手局；B 原時間 T0+26 秒
- **輸入**：A 以原身分呼叫 sync(R,該席雜湊,Clock(T))
- **觀測通道**：命令回傳後首讀 Store.savedGame(R)、moves(G)、members(R)及 Membership.room
- **預期輸出**：保存 timeout、B 勝；A、B 最後在線時間不變；到期來訪席讀回原房且無行棋資格；B 來訪列維持原身分
- **必須不變**：G、原一手及未續期席的原時間
- **預期 Red**：丟失應有期限結果，或過期者續期
- **需求依據**：FR-010、FR-015、US2-4

#### D29 在線方同步保存自身勝（C50）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync
- **意圖**：防止同步按已變更的時間判定資格。
- **前置條件**：Fixture「Store 期限局」的一手局；B 原時間 T0+26 秒
- **輸入**：B 以原身分呼叫 sync(R,該席雜湊,Clock(T))
- **觀測通道**：命令回傳後首讀 Store.savedGame(R)、moves(G)、members(R)及 Membership.room
- **預期輸出**：保存 timeout、B 勝；A 保留 T0；B 同步續期至 T；到期來訪席讀回原房且無行棋資格；B 來訪列維持原身分
- **必須不變**：G、原一手及未續期席的原時間
- **預期 Red**：丟失應有期限結果，或過期者續期
- **需求依據**：FR-010、FR-015、US2-4

#### D30 過期方同步讀等待（C51）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync
- **意圖**：防止同步按已變更的時間判定資格。
- **前置條件**：Fixture「Store 期限局」的一手局；B 原時間 T0+10 秒
- **輸入**：A 以原身分呼叫 sync(R,該席雜湊,Clock(T))
- **觀測通道**：命令回傳後首讀 Store.savedGame(R)、moves(G)、members(R)及 Membership.room
- **預期輸出**：應等待重連，D2 仍 in_progress、勝方空；A、B 最後在線時間不變；到期來訪席讀回原房且無行棋資格；B 來訪列維持原身分
- **必須不變**：G、原一手及未續期席的原時間
- **預期 Red**：丟失應有期限結果，或過期者續期
- **需求依據**：FR-010、FR-015、US2-4

#### D31 尚可返回方同步確定勝局（C52）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync
- **意圖**：防止同步按已變更的時間判定資格。
- **前置條件**：Fixture「Store 期限局」的一手局；B 原時間 T0+10 秒
- **輸入**：B 以原身分呼叫 sync(R,該席雜湊,Clock(T))
- **觀測通道**：命令回傳後首讀 Store.savedGame(R)、moves(G)、members(R)及 Membership.room
- **預期輸出**：保存 timeout、B 勝；A 保留 T0；B 同步續期至 T；到期來訪席讀回原房且無行棋資格；B 來訪列維持原身分
- **必須不變**：G、原一手及未續期席的原時間
- **預期 Red**：丟失應有期限結果，或過期者續期
- **需求依據**：FR-010、FR-015、US2-4

#### D32 雙席同到期同步作廢（C53）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync
- **意圖**：防止同步按已變更的時間判定資格。
- **前置條件**：Fixture「Store 期限局」的一手局；B 原時間 T0
- **輸入**：A 或 B（各新房） 以原身分呼叫 sync(R,該席雜湊,Clock(T))
- **觀測通道**：命令回傳後首讀 Store.savedGame(R)、moves(G)、members(R)及 Membership.room
- **預期輸出**：保存 void、勝方空；兩席最後在線時間不變；到期來訪席讀回原房且無行棋資格；B 來訪列維持原身分
- **必須不變**：G、原一手及未續期席的原時間
- **預期 Red**：丟失應有期限結果，或過期者續期
- **需求依據**：FR-010、FR-015、US2-4

#### D33 公開時間評估依另席狀態裁定（C55）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.assessRooms
- **意圖**：防止評估按錯誤的另席狀態裁定。
- **前置條件**：Fixture「Store 期限局」的一手局；B 分別原時間 T0+26、T0+10、T0
- **輸入**：assessRooms(Clock(T))。每列獨立，評估前後不送其他命令
- **觀測通道**：命令回傳後首讀 Store.savedGame(R)、moves(G)、members(R)
- **預期輸出**：依上述三列分別保存 timeout、B 勝；應等待重連，D2 仍 in_progress、勝方空；保存 void、勝方空。等待列僅由首讀確認未終局
- **必須不變**：原一手、G，兩席 lastSeenAt
- **預期 Red**：B 在線時仍未存逾時勝，或等待列提前作廢
- **需求依據**：FR-010、FR-015、US2-4

#### D34 期限落子 A／online｜timeout（C56）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play
- **意圖**：防止正確手在期限評估後仍留下棋步。
- **前置條件**：Fixture「Store 期限局」的空局；B 原時間 T0+26 秒；送出者為當前席
- **輸入**：A 傳 play(R,A 雜湊,u8,該手摘要,G,1,2,T)
- **觀測通道**：命令回傳後首讀 Store.savedGame(R)、moves(G)、members(R)及命令拒絕；如有房態回傳一併讀取
- **預期輸出**：原落子遭拒；保存 timeout、B 勝；兩席原時間維持
- **必須不變**：G、原棋步、原手數及兩席 lastSeenAt
- **預期 Red**：新棋步被保存，或首讀結果缺少應有終局
- **需求依據**：FR-005、FR-010、US2-4

#### D35 期限落子 B／online｜timeout（C57）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play
- **意圖**：防止正確手在期限評估後仍留下棋步。
- **前置條件**：Fixture「Store 期限局」的一手局；B 原時間 T0+26 秒；送出者為當前席
- **輸入**：B 傳 play(R,B 雜湊,u8,該手摘要,G,2,2,T)
- **觀測通道**：命令回傳後首讀 Store.savedGame(R)、moves(G)、members(R)及命令拒絕；如有房態回傳一併讀取
- **預期輸出**：原落子遭拒；保存 timeout、B 勝；兩席原時間維持
- **必須不變**：G、原棋步、原手數及兩席 lastSeenAt
- **預期 Red**：新棋步被保存，或首讀結果缺少應有終局
- **需求依據**：FR-005、FR-010、US2-4

#### D36 期限落子 A／away｜paused（C58）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play
- **意圖**：防止正確手在期限評估後仍留下棋步。
- **前置條件**：Fixture「Store 期限局」的空局；B 原時間 T0+10 秒；送出者為當前席
- **輸入**：A 傳 play(R,A 雜湊,u8,該手摘要,G,1,2,T)
- **觀測通道**：命令回傳後首讀 Store.savedGame(R)、moves(G)、members(R)及命令拒絕；如有房態回傳一併讀取
- **預期輸出**：原落子遭拒；應等待重連，D2 仍 in_progress、勝方空；兩席原時間維持
- **必須不變**：G、原棋步、原手數及兩席 lastSeenAt
- **預期 Red**：新棋步被保存，或首讀結果缺少應有終局
- **需求依據**：FR-005、FR-010、US2-4

#### D37 期限落子 B／away｜paused（C59）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play
- **意圖**：防止正確手在期限評估後仍留下棋步。
- **前置條件**：Fixture「Store 期限局」的一手局；B 原時間 T0+10 秒；送出者為當前席
- **輸入**：B 傳 play(R,B 雜湊,u8,該手摘要,G,2,2,T)
- **觀測通道**：命令回傳後首讀 Store.savedGame(R)、moves(G)、members(R)及命令拒絕；如有房態回傳一併讀取
- **預期輸出**：原落子遭拒；應等待重連，D2 仍 in_progress、勝方空；兩席原時間維持
- **必須不變**：G、原棋步、原手數及兩席 lastSeenAt
- **預期 Red**：新棋步被保存，或首讀結果缺少應有終局
- **需求依據**：FR-005、FR-010、US2-4

#### D38 期限落子 A／expired｜void（C60）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play
- **意圖**：防止正確手在期限評估後仍留下棋步。
- **前置條件**：Fixture「Store 期限局」的空局；B 原時間 T0；送出者為當前席
- **輸入**：A 傳 play(R,A 雜湊,u8,該手摘要,G,1,2,T)
- **觀測通道**：命令回傳後首讀 Store.savedGame(R)、moves(G)、members(R)及命令拒絕；如有房態回傳一併讀取
- **預期輸出**：原落子遭拒；保存 void、勝方空；兩席原時間維持
- **必須不變**：G、原棋步、原手數及兩席 lastSeenAt
- **預期 Red**：新棋步被保存，或首讀結果缺少應有終局
- **需求依據**：FR-005、FR-010、US2-4

#### D39 期限離房 A／online｜timeout（C62）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.leave
- **意圖**：防止離房套用錯誤的期限裁定。
- **前置條件**：Fixture「Store 期限局」的一手局；B 原時間 T0+26 秒
- **輸入**：A 傳 leave(R,A 雜湊,u8,離房摘要,Clock(T))
- **觀測通道**：命令回傳後首讀 Store.savedGame(R)、moves(G)、members(R)及命令回傳
- **預期輸出**：離房拒絕，兩席仍有效；保存 timeout、B 勝
- **必須不變**：G、原一手及仍可讀成員的原 lastSeenAt
- **預期 Red**：首讀無應有終局，或過期 A 的席位被釋出
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### D40 期限離房 B／online｜timeout（C63、C67）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.leave
- **意圖**：防止離房套用錯誤的期限裁定。
- **前置條件**：Fixture「Store 期限局」的一手局；B 原時間 T0+26 秒
- **輸入**：B 傳 leave(R,B 雜湊,u8,離房摘要,Clock(T))
- **觀測通道**：命令回傳後首讀 Store.savedGame(R)、moves(G)、members(R)及命令回傳
- **預期輸出**：離房確認並釋出 B 原席；保存 timeout、B 勝
- **必須不變**：G、原一手及仍可讀成員的原 lastSeenAt
- **預期 Red**：首讀無應有終局，或過期 A 的席位被釋出
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### D41 期限離房 A／away｜paused（C64）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.leave
- **意圖**：防止離房套用錯誤的期限裁定。
- **前置條件**：Fixture「Store 期限局」的一手局；B 原時間 T0+10 秒
- **輸入**：A 傳 leave(R,A 雜湊,u8,離房摘要,Clock(T))
- **觀測通道**：命令回傳後首讀 Store.savedGame(R)、moves(G)、members(R)及命令回傳
- **預期輸出**：離房拒絕，兩席仍有效；應等待重連，D2 仍 in_progress、勝方空
- **必須不變**：G、原一手及仍可讀成員的原 lastSeenAt
- **預期 Red**：首讀無應有終局，或過期 A 的席位被釋出
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### D42 期限離房 B／away｜resignation（C65、C67）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.leave
- **意圖**：防止離房套用錯誤的期限裁定。
- **前置條件**：Fixture「Store 期限局」的一手局；B 原時間 T0+10 秒
- **輸入**：B 傳 leave(R,B 雜湊,u8,離房摘要,Clock(T))
- **觀測通道**：命令回傳後首讀 Store.savedGame(R)、moves(G)、members(R)及命令回傳
- **預期輸出**：離房確認並釋出 B 原席；保存 resignation、A 勝
- **必須不變**：G、原一手及仍可讀成員的原 lastSeenAt
- **預期 Red**：首讀無應有終局，或過期 A 的席位被釋出
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### D43 期限離房 A／expired｜void（C66）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.leave
- **意圖**：防止離房套用錯誤的期限裁定。
- **前置條件**：Fixture「Store 期限局」的一手局；B 原時間 T0
- **輸入**：A 傳 leave(R,A 雜湊,u8,離房摘要,Clock(T))
- **觀測通道**：命令回傳後首讀 Store.savedGame(R)、moves(G)、members(R)及命令回傳
- **預期輸出**：離房拒絕，兩席仍有效；保存 void、勝方空
- **必須不變**：G、原一手及仍可讀成員的原 lastSeenAt
- **預期 Red**：首讀無應有終局，或過期 A 的席位被釋出
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### D44 勝手與離房競合只存首個終局（C41）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play；D1、D2、D3／Store.leave
- **意圖**：防止第二個命令覆寫首個終局。
- **前置條件**：Fixture「Store 六手勝前局」；時間固定 T0，A 當前、B 有效
- **輸入**：A play(R,A 雜湊,u9,落子摘要,G,7,1,T0) 與 B leave(R,B 雜湊,u10,離房摘要,Clock(T0))；分別 A 先確認、B 先確認、並送三列
- **觀測通道**：命令回傳後首讀 Store.savedGame(R) 與 moves(G)；有序列先讀第一個提交的結果才送第二個，並送保留兩回傳
- **預期輸出**：A 先：七手 connect_four、A 勝；B 先：六手 resignation、A 勝。並送恰為其中一組，若勝手確認則保存該手
- **必須不變**：前六步、G、A 勝的席位識別
- **預期 Red**：B 先已保存認輸，後續變為七手連四
- **需求依據**：FR-006、FR-008、FR-016

#### B31 原席同步接線與可見結果（C49、C69）

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止原身分無法讀回到期裁定。
- **前置條件**：Fixture「HTTP 一手局」；雙方 T0，停止自動同步；到 T0+26 秒由 B POST sync，使 B 保持在線
- **輸入**：A 以原憑證在 T POST sync，不帶 body
- **觀測通道**：HTTP 回應；首讀 savedGame(R)、members(R)
- **預期輸出**：200，youMemberId=A、canAct=false、finished、game.result=timeout、winnerMemberId=B；A 原時間 T0
- **必須不變**：G 與已確認的一手、A 原席
- **預期 Red**：A 仍取得 canAct=true 或時間被刷新
- **需求依據**：FR-010、FR-011、FR-015、US2-4

#### B32 重啟後同身分恢復（C47）

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止重啟後遺失原棋局或期限。
- **前置條件**：Fixture「HTTP 一手局」；原頁停止同步，B 在 T0+26 秒完成 sync；同庫關閉並重啟 HTTP 服務
- **輸入**：在 T0+29.999999 秒用 A 原憑證 POST sync
- **觀測通道**：HTTP 回應；首讀 members、savedGame
- **預期輸出**：200，R、原席及 G 與重啟前相同，playing，一手、B 下一手、in_progress，A 續期至此次時點
- **必須不變**：房碼、G、A 席位、棋盤、已確認手數、B 時間
- **預期 Red**：G 改變，或 A 未滿 30 秒卻不能續局
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### B33 房碼不是舊席憑證（C69）

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止別的訪客取得原席資料。
- **前置條件**：Fixture「HTTP 一手局」
- **輸入**：持 K 的 C 對 R POST sync，無 body；房碼列使用房碼作 Bearer，不持有 A/B 憑證
- **觀測通道**：HTTP 回應；Store.members(R)、savedGame(R)
- **預期輸出**：拒絕且回應不含原房、原盤面與訊息。他房憑證得 403 ROOM_FORBIDDEN
- **必須不變**：R 內原席與已確認棋步
- **預期 Red**：回 200 並顯示舊席識別
- **需求依據**：FR-011、FR-016、US2-3

#### B34 他房有效憑證不能續局（C69）

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止別的訪客取得原席資料。
- **前置條件**：Fixture「HTTP 一手局」；C 於另一房成功建房
- **輸入**：持 R2 原席憑證的 C 對 R POST sync，無 body；房碼列使用房碼作 Bearer，不持有 A/B 憑證
- **觀測通道**：HTTP 回應；Store.members(R)、savedGame(R)
- **預期輸出**：拒絕且回應不含原房、原盤面與訊息。他房憑證得 403 ROOM_FORBIDDEN
- **必須不變**：R 內原席與已確認棋步
- **預期 Red**：回 200 並顯示舊席識別
- **需求依據**：FR-011、FR-016、US2-3

#### B35 HTTP 勝手與離房競合（C41）

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`；B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止路由競合使終局被第二命令覆寫。
- **前置條件**：Fixture「HTTP 空局」；從先手 A 起先落 1,2,1,2,1,2
- **輸入**：A POST moves `{"operationId":"u11","gameId":"G","turnNumber":7,"columnNumber":1}`、B POST leave `{"operationId":"u12"}`。分別 A 先確認、B 先確認、並送
- **觀測通道**：HTTP 回應及 Store.savedGame 首讀，依 D44 的有序與並送方式
- **預期輸出**：保存結果集合與 D44 相同；兩有序列直接對應首個提交
- **必須不變**：前六手、G、勝方 A
- **預期 Red**：先完成勝手但最終保存認輸
- **需求依據**：FR-006、FR-008、FR-016

#### B36 HTTP 期限落子 A／online｜timeout（C56）

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止期限中的原座位仍可從 HTTP 落子。
- **前置條件**：Fixture「HTTP 期限局」；以空局開始；B 原時間 T0+26 秒
- **輸入**：A 在 T 帶原 Bearer POST moves `{"operationId":"u9","gameId":"G","turnNumber":1,"columnNumber":2}`
- **觀測通道**：HTTP 回應；以 Store 首讀棋步、結果與在線時間
- **預期輸出**：依合約拒絕原命令；保存 timeout、B 勝；雙席時間不變
- **必須不變**：G、原棋步、手數、兩席時間
- **預期 Red**：回 200 確認新棋步，或首讀保存錯誤的終局
- **需求依據**：FR-005、FR-010、US2-4

#### B37 HTTP 期限落子 B／online｜timeout（C57）

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止期限中的原座位仍可從 HTTP 落子。
- **前置條件**：Fixture「HTTP 期限局」；一手局；B 原時間 T0+26 秒
- **輸入**：B 在 T 帶原 Bearer POST moves `{"operationId":"u9","gameId":"G","turnNumber":2,"columnNumber":2}`
- **觀測通道**：HTTP 回應；以 Store 首讀棋步、結果與在線時間
- **預期輸出**：依合約拒絕原命令；保存 timeout、B 勝；雙席時間不變
- **必須不變**：G、原棋步、手數、兩席時間
- **預期 Red**：回 200 確認新棋步，或首讀保存錯誤的終局
- **需求依據**：FR-005、FR-010、US2-4

#### B38 HTTP 期限落子 A／away｜paused（C58）

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止期限中的原座位仍可從 HTTP 落子。
- **前置條件**：Fixture「HTTP 期限局」；以空局開始；B 原時間 T0+10 秒
- **輸入**：A 在 T 帶原 Bearer POST moves `{"operationId":"u9","gameId":"G","turnNumber":1,"columnNumber":2}`
- **觀測通道**：HTTP 回應；以 Store 首讀棋步、結果與在線時間
- **預期輸出**：依合約拒絕原命令；應等待重連，D2 仍 in_progress、勝方空；雙席時間不變
- **必須不變**：G、原棋步、手數、兩席時間
- **預期 Red**：回 200 確認新棋步，或首讀保存錯誤的終局
- **需求依據**：FR-005、FR-010、US2-4

#### B39 HTTP 期限落子 B／away｜paused（C59）

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止期限中的原座位仍可從 HTTP 落子。
- **前置條件**：Fixture「HTTP 期限局」；一手局；B 原時間 T0+10 秒
- **輸入**：B 在 T 帶原 Bearer POST moves `{"operationId":"u9","gameId":"G","turnNumber":2,"columnNumber":2}`
- **觀測通道**：HTTP 回應；以 Store 首讀棋步、結果與在線時間
- **預期輸出**：依合約拒絕原命令；應等待重連，D2 仍 in_progress、勝方空；雙席時間不變
- **必須不變**：G、原棋步、手數、兩席時間
- **預期 Red**：回 200 確認新棋步，或首讀保存錯誤的終局
- **需求依據**：FR-005、FR-010、US2-4

#### B40 HTTP 期限落子 A／expired｜void（C60）

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止期限中的原座位仍可從 HTTP 落子。
- **前置條件**：Fixture「HTTP 期限局」；以空局開始；B 原時間 T0
- **輸入**：A 在 T 帶原 Bearer POST moves `{"operationId":"u9","gameId":"G","turnNumber":1,"columnNumber":2}`
- **觀測通道**：HTTP 回應；以 Store 首讀棋步、結果與在線時間
- **預期輸出**：依合約拒絕原命令；保存 void、勝方空；雙席時間不變
- **必須不變**：G、原棋步、手數、兩席時間
- **預期 Red**：回 200 確認新棋步，或首讀保存錯誤的終局
- **需求依據**：FR-005、FR-010、US2-4

#### B41 HTTP 期限離房 A／online｜timeout（C62）

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止HTTP 離房破壞期限裁定。
- **前置條件**：Fixture「HTTP 期限局」；B 原時間 T0+26 秒
- **輸入**：A 在 T 帶原 Bearer POST leave `{"operationId":"u9"}`
- **觀測通道**：HTTP 回應；命令回傳後首讀 Store.savedGame(R)、moves(G)、members(R)
- **預期輸出**：拒絕，A、B 仍有效；保存 timeout、B 勝
- **必須不變**：G、原一手及可讀取的原在線時間
- **預期 Red**：HTTP 回應與持久結果不符該列期限規則
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### B42 HTTP 期限離房 B／online｜timeout（C63、C67）

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止HTTP 離房破壞期限裁定。
- **前置條件**：Fixture「HTTP 期限局」；B 原時間 T0+26 秒
- **輸入**：B 在 T 帶原 Bearer POST leave `{"operationId":"u9"}`
- **觀測通道**：HTTP 回應；命令回傳後首讀 Store.savedGame(R)、moves(G)、members(R)
- **預期輸出**：200 且有效席只含 A；保存 timeout、B 勝
- **必須不變**：G、原一手及可讀取的原在線時間
- **預期 Red**：HTTP 回應與持久結果不符該列期限規則
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### B43 HTTP 期限離房 A／away｜paused（C64）

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止HTTP 離房破壞期限裁定。
- **前置條件**：Fixture「HTTP 期限局」；B 原時間 T0+10 秒
- **輸入**：A 在 T 帶原 Bearer POST leave `{"operationId":"u9"}`
- **觀測通道**：HTTP 回應；命令回傳後首讀 Store.savedGame(R)、moves(G)、members(R)
- **預期輸出**：拒絕，A、B 仍有效；應等待重連，D2 仍 in_progress、勝方空
- **必須不變**：G、原一手及可讀取的原在線時間
- **預期 Red**：HTTP 回應與持久結果不符該列期限規則
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### B44 HTTP 期限離房 B／away｜resignation（C65、C67）

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止HTTP 離房破壞期限裁定。
- **前置條件**：Fixture「HTTP 期限局」；B 原時間 T0+10 秒
- **輸入**：B 在 T 帶原 Bearer POST leave `{"operationId":"u9"}`
- **觀測通道**：HTTP 回應；命令回傳後首讀 Store.savedGame(R)、moves(G)、members(R)
- **預期輸出**：200 且有效席只含 A；保存 resignation、A 勝
- **必須不變**：G、原一手及可讀取的原在線時間
- **預期 Red**：HTTP 回應與持久結果不符該列期限規則
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### B45 HTTP 期限離房 A／expired｜void（C66）

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止HTTP 離房破壞期限裁定。
- **前置條件**：Fixture「HTTP 期限局」；B 原時間 T0
- **輸入**：A 在 T 帶原 Bearer POST leave `{"operationId":"u9"}`
- **觀測通道**：HTTP 回應；命令回傳後首讀 Store.savedGame(R)、moves(G)、members(R)
- **預期輸出**：拒絕，A、B 仍有效；保存 void、勝方空
- **必須不變**：G、原一手及可讀取的原在線時間
- **預期 Red**：HTTP 回應與持久結果不符該列期限規則
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### J02 斷線後返回或接受逾時（C46、C68）

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3、B2、B3／棋盤、等待、原頁重整
- **意圖**：防止原頁在期限內無法續局。
- **前置條件**：Fixture「一手雙頁局」；兩份獨立資料，A 停止網路請求，B 依指定點同步
- **輸入**：
  1. 將時鐘推到 T0+5 秒，B 保持連線並嘗試點欄 2；以 B 原身分另送該合法手數的 moves 請求確認拒絕。
  2. 續局列：在 T0+26 秒保持 B 在線，在 T0+29.999999 秒讓 A 原分頁恢復連線並重整。
  3. 逾時列：A 保持離線，B T0+26 秒在線，到 T0+30 秒由 B 同步；A 在 T0+31 秒重連原頁。
- **觀測通道**：兩頁狀態文字與欄位、原同步快照與拒絕回應；前後比棋盤及原席
- **預期輸出**：
  1. B 看到「等待重連」，欄停用；合法手數請求遭拒，仍一手。
  2. A 回原房與原席、同 G、一手及原輪到 B；B 欄恢復可用。
  3. B 看到對手重連逾時、自己獲勝；A 返回讀同一結果，雙頁鎖盤。
- **必須不變**：同房碼、G、原確認棋步及席位
- **預期 Red**：A 在期限前重整後回到模式選單，或到期後重新開放行棋
- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4

#### F21 頁面確認認輸後對手鎖盤（C39）

- **類型**：TDD Slice
- **介面／seam**：F2、F3／離房與終局
- **意圖**：防止對手仍可在認輸後落子。
- **前置條件**：Fixture「一手雙頁局」；兩人在線
- **輸入**：A 點「離開房間」，看見「離開將判為認輸」後確認
- **觀測通道**：B 的勝負文字、手數與落子欄
- **預期輸出**：顯示 B 獲勝、A 已認輸；欄停用
- **必須不變**：原一手棋盤與手數
- **預期 Red**：仍顯示 B 可落子
- **需求依據**：FR-008、US2-1

## US3 在同一房間交換訊息

### Seams

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| POST /api/online/rooms/{roomId}/messages | B4、D1、D4 | 發訊授權、字數、重播、競態、回傳及可讀的保存結果 | 無公開直接聊天 Store／Service 宣告，無法排除排程先裁定 |
| GET /api/online/rooms/{roomId}/messages；Store.savedGame、moves、members | B4、D2、D3、D4 | 訊息順序、房外隔離、獨立讀時間及棋局 | 不能由讀取者證明其他命令的寫入歸因 |
| POST /api/online/rooms/{roomId}/sync | B3 | 原房訊息恢復、房外不可讀 | 會評估與續期，不能用作期限副作用首讀 |
| 聊天欄、原頁重整、外部訪客畫面 | F2、F3、F4 | 發訊者、純文字、順序、草稿保留及原位恢復 | 資料庫寫入者與排程先後 |

期限案的業務寫入口是 B4 POST；B2 moves、B3 sync/leave 及排程可以另做期限處理。獨立 Store 首讀及 B4 GET 可取證，前者無聊天提交操作。依 research §3、合約 sendMessage/listMessages 及 D4。

### Fixtures

| Fixture | 內容與公開建立方式 | 最早可用 |
| --- | --- | --- |
| 有一則房內訊息的房 | HTTP 一手局，A 以 POST messages/u6 送「好」，B GET 驗首筆序號 1 | US3 B51 之後 |
| 雙頁原房聊天 | 「兩個線上頁面」先手按欄 1，兩頁各保留原身分、房碼及已確認的一手；房外小美為獨立情境 | US3 第一案開始，建立 seam 已於 US1 J01 驗證 |

### 測試案例

#### B51 房內一字可送可讀（C71）

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST/GET messages
- **意圖**：防止合法席無法在合約允許的房間階段發訊。
- **前置條件**：Fixture「HTTP 雙席等候房」、Fixture「HTTP 空局」、Fixture「HTTP 空局」 先下欄 1,2,1,2,1,2,1 成連四，三列各新房
- **輸入**：A POST messages `{"operationId":"u20","messageText":"好"}`
- **觀測通道**：HTTP 回應；兩席分別 `GET /api/online/rooms/{roomId}/messages`；在發前及 GET 後讀 Store.savedGame、moves
- **預期輸出**：200；兩席各讀到唯一第 1 筆「好」，帶 A 的 memberId 及暱稱；receipt.message 與清單相同
- **必須不變**：各列原棋步、結果及回合；等候列始終無棋局
- **預期 Red**：終局原席送出「好」被拒，或未能讀回原字
- **需求依據**：FR-012、FR-013、FR-015、US3-1

#### B52 99 與 100 個非 BMP 碼位（C72）

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`；B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止把合法長度按 UTF-16 單元誤算。
- **前置條件**：Fixture「HTTP 一手局」；兩列各用空清單
- **輸入**：A 以 u6 各送「😀」重複 99、100 次作為 messageText
- **觀測通道**：HTTP 回應；兩席分別 `GET /api/online/rooms/{roomId}/messages`
- **預期輸出**：兩列各 200；每房唯一一筆序號 1，GET 文字逐碼位與原輸入相同
- **必須不變**：一手盤與回合
- **預期 Red**：100 個非 BMP 碼位遭超長拒絕
- **需求依據**：FR-012、FR-013、FR-015

#### B53 拒 101 個碼位（C73）

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`；B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止不合規文字加入既有清單。
- **前置條件**：Fixture「有一則房內訊息的房」
- **輸入**：A 以 u7 送「好」重複 101 次作為 messageText
- **觀測通道**：HTTP 回應；兩席分別 `GET /api/online/rooms/{roomId}/messages`
- **預期輸出**：400，訊息超長提示；清單仍只有序號 1、小明、「好」
- **必須不變**：原訊息與順序
- **預期 Red**：回 200 並多一筆
- **需求依據**：FR-013、US3-2

#### B54 拒純空白（C74）

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`；B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止不合規文字加入既有清單。
- **前置條件**：Fixture「有一則房內訊息的房」
- **輸入**：A 送 `{"operationId":"u7","messageText":"  "}`
- **觀測通道**：HTTP 回應；兩席分別 `GET /api/online/rooms/{roomId}/messages`
- **預期輸出**：400 MESSAGE_BLANK；清單仍只有序號 1、小明、「好」
- **必須不變**：原訊息與順序
- **預期 Red**：回 200 並多一筆
- **需求依據**：FR-013、US3-2

#### B55 房外 GET 不外洩（C75）

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止憑房碼即可讀訊息。
- **前置條件**：Fixture「有一則房內訊息的房」；C 持房碼、使用自己的 Bearer
- **輸入**：C 對 R GET messages
- **觀測通道**：HTTP 回應；房內 A GET
- **預期輸出**：403 ROOM_FORBIDDEN；外部回應無訊息與原房快照
- **必須不變**：A 仍讀得原一則
- **預期 Red**：C 讀到第 1 筆原訊息
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### B56 房外同步不外洩（C75）

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止透過同步繞過聊天讀取權限。
- **前置條件**：Fixture「有一則房內訊息的房」；C 使用自己的 Bearer
- **輸入**：C 對 R POST sync，不帶 body
- **觀測通道**：HTTP 回應；A GET messages
- **預期輸出**：403 ROOM_FORBIDDEN，無任何房內資料或訊息
- **必須不變**：A 仍讀得原一則
- **預期 Red**：同步回應含 messageText「好」
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### B57 房外 POST 不新增訊息（C76）

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`；B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止非成員可新增房內訊息。
- **前置條件**：Fixture「有一則房內訊息的房」
- **輸入**：C 在 R 送 `{"operationId":"u7","messageText":"外部"}`
- **觀測通道**：HTTP 回應；兩席分別 `GET /api/online/rooms/{roomId}/messages`
- **預期輸出**：403 ROOM_FORBIDDEN；兩席列表恰一筆原訊息
- **必須不變**：原序號、發訊者、內容
- **預期 Red**：回 200 且多「外部」
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### B58 並送相同發訊識別（C77）

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST/GET messages
- **意圖**：防止同一文字操作多次確認。
- **前置條件**：Fixture「有一則房內訊息的房」
- **輸入**：B 並送兩份 `{"operationId":"u7","messageText":"收到"}`，完成後再重送同份
- **觀測通道**：HTTP 回應；兩席分別 `GET /api/online/rooms/{roomId}/messages`
- **預期輸出**：三份 200 同收據；兩席清單恰好前筆「好」序號 1、後筆「收到」序號 2
- **必須不變**：原首筆內容、序號及 A 暱稱
- **預期 Red**：序號 2、3 皆出現「收到」
- **需求依據**：FR-012、FR-016

#### B59 兩個新操作按保存序號排列（C78）

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST/GET messages
- **意圖**：防止不同發訊共用同一序號。
- **前置條件**：Fixture「有一則房內訊息的房」
- **輸入**：A 與 B 分別並送 `{"operationId":"u7","messageText":"甲"}`、`{"operationId":"u8","messageText":"乙"}`
- **觀測通道**：HTTP 回應；兩席分別 `GET /api/online/rooms/{roomId}/messages`
- **預期輸出**：兩份 200 各預期文字與發訊者；新增兩筆序號 2、3 依各自確認排序，兩席清單逐筆一致
- **必須不變**：序號 1 及原訊息
- **預期 Red**：兩個收據皆為序號 2
- **需求依據**：FR-012、FR-015、FR-016

#### B60 重啟後讀回終局與完整訊息（C81）

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D4／sync、GET messages
- **意圖**：防止重啟後歷史棋局或訊息失去保存。
- **前置條件**：Fixture「有一則房內訊息的房」；B POST messages `{"operationId":"u7","messageText":"收到"}`；先手第 1 手已落欄 1，接續欄 2,1,2,1,2,1 至連四；保留終局與兩列表
- **輸入**：保留同庫及憑證，於 T0+1 秒重啟 HTTP。A、B 各 GET messages，再由 A POST sync
- **觀測通道**：HTTP 回應；兩席 GET 列表、A 同步與 Store.savedGame
- **預期輸出**：皆 200，兩席讀小明「好」、小華「收到」，序號 1,2；R、A、G、七手、connect_four 與原勝方相同
- **必須不變**：原盤面、已確認手數、席位、訊息順序與結果
- **預期 Red**：重啟後 GET 少一筆、順序顛倒，或 G 改變
- **需求依據**：FR-012、FR-015、SC-004、US3-1

#### B61 期限發訊 A／online｜timeout（C82）

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`；B4／`GET /api/online/rooms/{roomId}/messages`；D2、D3／Store 首讀
- **意圖**：防止期限發訊沒有依原席資格保留應有結果。
- **前置條件**：Fixture「HTTP 期限局」；B 原時間 T0+26 秒；無先前訊息，停送其他用戶操作
- **輸入**：A 在 T 以原 Bearer 送 `{"operationId":"u9","messageText":"還在嗎"}`
- **觀測通道**：HTTP 回應 完成後首讀 savedGame、moves、members；另由仍可讀的原席 GET 訊息
- **預期輸出**：拒絕發送，無新訊息；保存 timeout、B 勝；兩席時間等於前值
- **必須不變**：G、原一手、兩席原 lastSeenAt
- **預期 Red**：過期 A 獲成功收據，或另席在線卻未保存 B 勝
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### B62 期限發訊 B／online｜timeout（C83）

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`；B4／`GET /api/online/rooms/{roomId}/messages`；D2、D3／Store 首讀
- **意圖**：防止期限發訊沒有依原席資格保留應有結果。
- **前置條件**：Fixture「HTTP 期限局」；B 原時間 T0+26 秒；無先前訊息，停送其他用戶操作
- **輸入**：B 在 T 以原 Bearer 送 `{"operationId":"u9","messageText":"還在嗎"}`
- **觀測通道**：HTTP 回應 完成後首讀 savedGame、moves、members；另由仍可讀的原席 GET 訊息
- **預期輸出**：200，唯一訊息序號 1、發訊者 B、文字「還在嗎」；保存 timeout、B 勝；兩席時間等於前值
- **必須不變**：G、原一手、兩席原 lastSeenAt
- **預期 Red**：過期 A 獲成功收據，或另席在線卻未保存 B 勝
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### B63 期限發訊 A／away｜paused（C84）

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`；B4／`GET /api/online/rooms/{roomId}/messages`；D2、D3／Store 首讀
- **意圖**：防止期限發訊沒有依原席資格保留應有結果。
- **前置條件**：Fixture「HTTP 期限局」；B 原時間 T0+10 秒；無先前訊息，停送其他用戶操作
- **輸入**：A 在 T 以原 Bearer 送 `{"operationId":"u9","messageText":"還在嗎"}`
- **觀測通道**：HTTP 回應 完成後首讀 savedGame、moves、members；另由仍可讀的原席 GET 訊息
- **預期輸出**：拒絕發送，無新訊息；應等待重連，D2 仍 in_progress、勝方空；兩席時間等於前值
- **必須不變**：G、原一手、兩席原 lastSeenAt
- **預期 Red**：過期 A 獲成功收據，或另席在線卻未保存 B 勝
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### B64 期限發訊 B／away｜paused（C85）

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`；B4／`GET /api/online/rooms/{roomId}/messages`；D2、D3／Store 首讀
- **意圖**：防止期限發訊沒有依原席資格保留應有結果。
- **前置條件**：Fixture「HTTP 期限局」；B 原時間 T0+10 秒；無先前訊息，停送其他用戶操作
- **輸入**：B 在 T 以原 Bearer 送 `{"operationId":"u9","messageText":"還在嗎"}`
- **觀測通道**：HTTP 回應 完成後首讀 savedGame、moves、members；另由仍可讀的原席 GET 訊息
- **預期輸出**：200，唯一訊息序號 1、發訊者 B、文字「還在嗎」；應等待重連，D2 仍 in_progress、勝方空；兩席時間等於前值
- **必須不變**：G、原一手、兩席原 lastSeenAt
- **預期 Red**：過期 A 獲成功收據，或另席在線卻未保存 B 勝
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### B65 期限發訊 A／expired｜void（C86）

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`；B4／`GET /api/online/rooms/{roomId}/messages`；D2、D3／Store 首讀
- **意圖**：防止期限發訊沒有依原席資格保留應有結果。
- **前置條件**：Fixture「HTTP 期限局」；B 原時間 T0；無先前訊息，停送其他用戶操作
- **輸入**：A 在 T 以原 Bearer 送 `{"operationId":"u9","messageText":"還在嗎"}`
- **觀測通道**：HTTP 回應 完成後首讀 savedGame、moves、members；另由仍可讀的原席 GET 訊息
- **預期輸出**：拒絕發送，無新訊息；保存 void、勝方空；兩席時間等於前值
- **必須不變**：G、原一手、兩席原 lastSeenAt
- **預期 Red**：過期 A 獲成功收據，或另席在線卻未保存 B 勝
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### B66 正常送訊息不續期（C87）

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`；D2、D3／Store 首讀
- **意圖**：防止發訊錯誤刷新最後在線。
- **前置條件**：Fixture「有一則房內訊息的房」；雙席時間 T0，無其他請求
- **輸入**：A 在 T0+1 秒送 `{"operationId":"u7","messageText":"換你"}`
- **觀測通道**：HTTP 回應；命令回傳後首讀 Store.savedGame(R)、moves(G)、members(R)；GET
- **預期輸出**：200、序號 2，雙席 lastSeenAt 仍 T0；棋局仍在進行中
- **必須不變**：原棋步、結果、回合、兩席時間及原訊息
- **預期 Red**：members(A) 讀到 T0+1 秒
- **需求依據**：FR-010、FR-012

#### B67 讀訊息不續期也不裁定（C88）

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`；D2、D3／Store 首讀
- **意圖**：防止讀取訊息改寫在線或棋局。
- **前置條件**：Fixture「HTTP 期限局」；B 原時間 T0+26 秒；在未到期時先建立序號 1 的「好」，記錄到期前基準
- **輸入**：T 時由 B GET /api/online/rooms/{roomId}/messages；無其他請求
- **觀測通道**：HTTP 回應；GET 前後立即讀 savedGame、moves、members
- **預期輸出**：200 且讀回序號 1；B 的最後在線維持 T0+26 秒。對照前後 D2，結果無變化時記錄；有逾時裁定時依風險判斷歸因能力
- **必須不變**：原清單及棋步、兩席在線時間
- **預期 Red**：GET 後 B 的 lastSeenAt 變成 T；若已證明無其他寫入者且結果仍在 GET 期間變化，亦失敗
- **需求依據**：FR-010、FR-012、FR-015

#### J03 雙席聊天與原頁重整（C79、C80）

- **類型**：Acceptance Journey
- **介面／seam**：F3、F4、B3、B4／原頁、聊天、房外限制
- **意圖**：防止聊天重整後遺失順序或原房資訊。
- **前置條件**：Fixture「雙頁原房聊天」；兩頁均在線且期限內，C 使用小美的新分頁
- **輸入**：
  1. A 在聊天欄送「好」。
  2. B 送 `<b>將軍</b>`，兩頁都展開聊天清單。
  3. C 持 K，對 R 以自己的身分嘗試 GET 訊息與 POST「外部」，檢查小美頁面。
  4. A 原分頁重新整理，再檢查兩頁。
- **觀測通道**：兩席聊天文字、顯示順序與發訊者、棋盤、回合；房外頁及其 B4 回應；同頁恢復快照
- **預期輸出**：
  1. 兩頁均顯示一筆小明「好」。
  2. 兩頁順序皆為小明「好」、小華 `<b>將軍</b>`；後筆為原樣文字且未生成粗體元素。
  3. C 讀到零則且無法新增訊息；房內仍兩筆。
  4. A 恢復原房、原席、一手盤面及原回合；兩頁仍同兩筆、同次序、同暱稱。
- **必須不變**：兩席原房、原棋局、回合與確認棋步；兩筆訊息建立後的順序
- **預期 Red**：A 重整後只見一筆、顛倒次序或把標記當元素
- **需求依據**：FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-2、US3-3

#### F31 超長提示（C73）

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入
- **意圖**：防止無效聊天未顯示對應提示。
- **前置條件**：Fixture「雙頁原房聊天」；A 先成功傳「好」，兩頁各一筆
- **輸入**：B 輸入「好」重複 101 次，按傳送
- **觀測通道**：B 欄下提示、草稿；兩頁訊息清單
- **預期輸出**：「訊息最多 100 字」；草稿保留、無新增
- **必須不變**：既有小明「好」一筆及順序
- **預期 Red**：沒有提示且清單出現無效訊息
- **需求依據**：FR-013、US3-2

#### F32 空白提示（C74）

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入
- **意圖**：防止無效聊天未顯示對應提示。
- **前置條件**：Fixture「雙頁原房聊天」；A 先成功傳「好」，兩頁各一筆
- **輸入**：B 輸入兩個空格，按傳送
- **觀測通道**：B 欄下提示、草稿；兩頁訊息清單
- **預期輸出**：「請輸入訊息」；草稿保留、無新增
- **必須不變**：既有小明「好」一筆及順序
- **預期 Red**：沒有提示且清單出現無效訊息
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| 編號 | 門檻 | 涵蓋方式 | 案例 |
| --- | --- | --- | --- |
| NFR-001 | 本機前景雙頁，對手在確認後 2000 ms 內見到該手與新回合 | 單次結果可直接斷言的 TDD Slice | F08 |

## 需求涵蓋

| 需求或驗收情境 | 案例 |
| --- | --- |
| FR-001 | D01、D02、B01、B02、B03、B04、B05、J01、F01、F02 |
| FR-002 | D02、B03、B06、B07、B08、B10、B13、B14 |
| FR-003 | D03、D04、D05、B09、B11、J01 |
| FR-004 | D08、B15、J01、F03、F04、F08 |
| FR-005 | D08、D09、D10、B15、B16、B17、B18、B19、B20、B21、B22、B23、D23、D34、D35、D36、D37、D38、B36、B37、B38、B39、B40 |
| FR-006 | D11、D12、D13、J01、D21、D44、B35 |
| FR-007 | D06、B12、B14 |
| FR-008 | D20、D21、D39、D40、D41、D42、D43、D44、B35、B41、B42、B43、B44、B45、F21 |
| FR-009 | D22、D23、D24、D25、D27、J02 |
| FR-010 | D08、D20、D21、D22、D23、D24、D25、D26、D27、D28、D29、D30、D31、D32、D33、D34、D35、D36、D37、D38、D39、D40、D41、D42、D43、B31、B32、B36、B37、B38、B39、B40、B41、B42、B43、B44、B45、J02、B61、B62、B63、B64、B65、B66、B67 |
| FR-011 | D26、B31、B32、B33、B34、J02 |
| FR-012 | B51、B52、B58、B59、B60、B61、B62、B63、B64、B65、B66、B67、J03 |
| FR-013 | B51、B52、B53、B54、B55、B56、B57、B61、B62、B63、B64、B65、J03、F31、F32 |
| FR-014 | J03 |
| FR-015 | D01、D02、D04、D08、D11、D12、D13、B01、B15、D20、D21、D26、D28、D29、D30、D31、D32、D33、B31、B32、J02、B51、B52、B59、B60、B67、J03 |
| FR-016 | D05、D07、D09、D10、B02、B07、B08、B10、B11、B12、B13、B14、B16、B17、B18、B19、B20、B21、B22、B23、B24、B25、B26、D21、D39、D40、D41、D42、D43、D44、B33、B34、B35、B41、B42、B43、B44、B45、B55、B56、B57、B58、B59、B61、B62、B63、B64、B65 |
| FR-017 | F05、F06 |
| FR-018 | F07 |
| NFR-001 | F08 |
| SC-001 | J01 |
| SC-002 | F08 |
| SC-003 | D09、D10 |
| SC-004 | D26、B32、J02、B60、J03 |
| SC-005 | B55、B56、B57、J03 |
| US1-1 | D01、D02、B01、B03、J01 |
| US1-2 | B06、B07、B10、B13、B14 |
| US1-3 | D03、D04、D05、B09、J01 |
| US1-4 | D08、B15、J01、F03、F04、F08 |
| US1-5 | B16、B17、B18、B19、B20、B21、B22、B23 |
| US1-6 | D11、D12、D13、J01 |
| US1-7 | D06、B14 |
| US1-8 | F05、F06、F07 |
| US2-1 | D20、F21 |
| US2-2 | D23、D24、J02 |
| US2-3 | D25、D26、B32、B33、B34、J02 |
| US2-4 | D21、D27、D28、D29、D30、D31、D32、D33、D34、D35、D36、D37、D38、D39、D40、D41、D42、D43、B31、B36、B37、B38、B39、B40、B41、B42、B43、B44、B45、J02 |
| US3-1 | B51、B60、J03 |
| US3-2 | B53、B54、B55、B56、B57、J03、F31、F32 |
| US3-3 | J03 |

FR-002、FR-005、FR-007、FR-016 的交易、准入拒絕及競態由後端組出具主要證據，頁面正向流程使用已確認回應，未另仿真同一交易。FR-014 的畫面純文字語意、FR-017、FR-018、NFR-001、SC-001、SC-002 由前端雙頁組斷言，後端無渲染、模式選單或對手畫面時鐘。SC-003 由直接 Store 保留兩提交回應及首次持久讀取，前端無法穩定安排同手請求到達順序。其餘案例依上述欄位驗其實際可觀測效果。

## 風險與未涵蓋

- **C70 部分寫入失敗**。計畫 B3 要求單一房間交易回滾後依原時間重評。公開 Connections 可提供連線，現有來源未證實能在指定寫入後、提交前可靠地觸發失敗。此草稿保留風險，未將部分失敗回滾列為已覆蓋。
- **C44、C55 及等待期限列的持久房態**。直接 assessRooms 可隔離，savedGame、moves、members 首讀可見棋局結果、棋步與時間。三者不回傳持久房間狀態。D24 後續 sync 可重新使房暫停，因此只能驗證 B 最後可看到暫停，無法歸因於 assessRooms。D23、D33–D43 的等待列首讀能排除提前終局，但直接命令沒有房態時不能證明已持久化 paused。需找有唯讀房態的公開入口或獨立保存證據。
- **C67 離房者時間**。members 只列有效席，D20、D40、D42、B42、B44 驗證釋位、裁定與留下者時間。離房後對離房者 lastSeenAt 無公開讀取證據。
- **C82–C88 HTTP 期限寫入者**。B61–B65 可透過回應、直接 Store 首讀與 GET 驗證原命令資格、可讀結果、棋步和適用的在線時間。B67 的 GET 前後可讀結果，仍欠缺沒有背景寫入者的能力。固定 Clock 只控制業務時鐘。HTTP context 及排程可能先裁定，也可能在 GET 期間裁定；其他同時請求需停送。沒有公開發訊 Store 或可信排程隔離入口，不能單憑相同終局歸因 POST，或單憑終局變化歸因 GET。雙過期均無可用原席讀取時，B65 只證明命令拒絕與 D2/D3 首讀，新增訊息是否保存需不受期限阻擋的公開唯讀證據。
- **HTTP 角色與錯誤細節**。期限與棋局規則共同阻止命令時只比合約可判定的拒絕及必要副作用。B05、B20、B53 驗有依據的拒絕與提示語意，避免假定結構驗證與欄位驗證的細代碼優先序。Store 例外細型別與回傳接線部分只有宣告。房滿且已開局的細錯碼以合約狀態為來源，實作驗證時須確認分支的可達性。
- **工具與執行證據**。現有目錄提供參考宣告、查詢、測試環境摘錄及設計。實際遷移、HTTP 接線與時鐘注入、排程接線、兩種先手配置、既有人機規則、Playwright 觀測入口及本機 2 秒門檻均待可執行系統。人機案只涵蓋選單、合法的一手與電腦運算期間的控制。
- **選案來源**。工作目錄有 selected.md，其引用的 candidates.md 未隨附。案例識別以 selected.md 為準。
