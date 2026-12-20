# 四子棋線上雙人對戰測試規劃初稿

Phase 2 步驟 5。選案及案例去向以 [selected.md](selected.md) 為準。案例 ID 沿用選案 ID，執行及開發順序依各節內的排列。這份文件記錄規劃和待查能力，尚未執行測試。

## 測試範疇

- 規劃輸入：[spec.md](project/specs/001-connect-four-online/spec.md)、[plan.md](project/specs/001-connect-four-online/plan.md)、[techstack.md](project/specs/001-connect-four-online/techstack.md)、[research.md](project/specs/001-connect-four-online/research.md)、[HTTP 合約](project/specs/001-connect-four-online/contracts/openapi.yaml)、[資料模型](project/specs/001-connect-four-online/data/data-model.dbml) 及 [UI 規劃](project/specs/001-connect-four-online/ui/plan.md)。以下原始碼、合約及命令的文字路徑均相對專案根。
- 納入雙人線上建房、准入、準備、棋局、離開、期限、重啟、房內訊息和同機／人機行為，以及例行請求與定時評估對已確認資料的保護。
- 不納入對戰技能、公開配對、帳號、排行榜、線上再戰或單方重開、跨裝置接管及歷史清單。依 spec.md 的 Out of Scope。必要效果暫缺控制的情境仍按凍結去向保留，證據限制見文末。

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
| --- | --- | --- | --- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立席位、棋局、行棋、同步和離席的基本路徑。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 需有原席、合法已存棋步及同一個原身分的快照。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 共用准入、回合、期限和同庫重啟路徑。 |

各故事按直接資料存取、後端、畫面旅程、前端案例的順序排列。混合觀測案例按其執行的操作歸組。每一案例從獨立資料起步。

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §2、§3.3 O1/O5、§4–5 | US1 | Chromium |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §3.3 O2、§3.4、§4–5 | US1、US2、US3 | Chromium |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3.3 O3、§4–5 | US2、US3 | Chromium |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3.3 O4、§4–5 | US3 | Chromium |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1 | JVM |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove、GameSnapshot、Move | US1、US2 | JVM |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom、info；data/data-model.dbml D3 | US1、US2、US3 | JVM |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages、MessageList | US3 | JVM |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml D1 | US1、US2、US3 | JVM |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml D2 | US1、US2、US3 | JVM |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml D3 | US2、US3 | JVM |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml D4 | US3 | JVM |

| 測試組 | 涵蓋介面 | 層級 | 命令 |
| --- | --- | --- | --- |
| JVM | B1–B4、D1–D4 | JUnit 5 規則及公開 Store；Spring Boot Test + Testcontainers MySQL 整合 | `mvn -f connect-four/backend/pom.xml verify` |
| Chromium | F1–F4 | Playwright 真雙頁與 UI；F2 的公開狀態協調另由 Node test runner 細測 | `npm --prefix connect-four/frontend run test:e2e`；C31a／b 的狀態輸入用 `npm --prefix connect-four/frontend test` |

命令與執行環境見 research.md §4 及 techstack.md。D4 隨 B4 經同庫重啟及 GET 驗證。

## Seams

| 公開邊界 | 介面 | 可抓到 | 取證限制與最早可用 |
| --- | --- | --- | --- |
| 模式選單、建房／入房表單、準備及席位面板 | F1 | 表單、席位、模式選擇及準備顯示錯誤 | 交易與收據用 JVM 組；畫面最早 AJ-01 |
| 棋盤欄位控制、回合／結果呈現、雙前景頁 | F2 | 顯示盤、可行棋者、結果和同步延遲 | 輸出不識別裁定寫入者；最早 AJ-01 |
| 同房最新快照的公開前端狀態入口 | F2 | 版本反轉、前一房回應污染目前房 | 入口待建，由 C31a 起；狀態測試本身不量網路或畫面延遲；UI §3.4、§5 |
| 原分頁重整、離線、重連提示與裁定面板 | F3 | 原席還原、鎖盤、終局提示錯誤 | 截止寫入者須獨立取證；最早 AJ-02；UI §3.3–5 |
| 聊天輸入、訊息清單與內容文字節點 | F4 | 順序、錯誤回饋、房外畫面、純文字呈現 | 後端權限／持久化由 B4 覆蓋；最早 AJ-03 |
| POST /api/online/rooms、/join、/{roomId}/ready | B1 | HTTP 准入、準備、收據、競爭結果 | 待實作接線，最早 C01、C03、C10；頁面錯誤不可由回應推定 |
| POST /api/online/rooms/{roomId}/moves；OnlineRoom.play/snapshot | B2 | HTTP 行棋身分、請求與回應；公開領域規則能驗落點與終局結果 | HTTP 最早 C24；領域最早 C25，只證明規則計算。參考 OnlineRoom.java.txt |
| POST /api/online/rooms/{roomId}/sync、/leave | B3 | 原身分、同步快照、離席及期限分支 | 最早 C30、C33；兩個入口都可能評估並保存期限，觀測逾時不能拿來當首讀 |
| POST、GET /api/online/rooms/{roomId}/messages | B4、D4 | 交易效果、授權、原文和排序；GET 只讀，可取證訊息 | 最早 C61H；缺獨立等價公開寫入入口；合約 sendMessage/listMessages |
| OnlineRoomStore.registerRoom、joinRoom、ready、play、leave、sync、assessRooms | D1、D2、D3、B3 | 用原席雜湊和同一操作鍵／時間驗交易結果；用 assessRooms 骨架驗沒有玩家動作的裁定 | 從 C39 起直接驗 Store 的行棋；assessRooms 由 C51a 起；各方法可建構證據見 research.md §3–4，HTTP 授權另保留。只有宣告和部分讀取實作，完整執行待開發 |
| OnlineRoomStore.members、savedGame、moves | D1、D2、D3 | 讀取有效席、準備、最後在線、已確認棋步與終局。依 research.md §3 及 Store 摘錄，只發出 SELECT | 從 C01 讀席位，C14 核對棋步。無公開唯讀 room.status、已離席者時間、收據全表或訊息寫入來源 |
| OnlineRoomStore(Connections) 與直接資料建立操作 createRoom、addMember、createGame、addMove | D1～D3 | 提供獨立連線與可讀的初始資料；C77a 可驗連線入口故障後的恢復 | 由 C39 建隔離資料；建立操作只布置可達狀態。尚無公開且可證明「部分寫入後、提交前」中斷的控制 |

research.md §2–4 的 OnlineRoomService.create/join/ready/play/leave/sync 為公開宣告候選，保留作為接線證據待驗。摘錄未提供能獨立建構並排除排程的 service factory。OnlineRoom 的 evaluate/checkIn/away/expired/resign 可計算規則，保存效果須取自交易邊界。定時元件可在 HTTP online context 中以固定延遲啟動，宣告見 OnlinePresenceScheduler.java。C46–C65 和 C79 的 D／H 分工與相關限制見個案及文末。

## 測試資料與環境

### 環境

- **資料庫**。每案例、獨立參數組或旅程分支，以全新的 `connect_four_test` MySQL 8.4 容器資料庫及專案 Flyway 遷移開始。只有重啟案例在該次流程保留容器與資料。後端 HTTP 綁獨立測試埠，參考環境允許動態連接埠；真雙頁採 research.md §2 的後端 8194、前端 5194。實際程式和依賴安裝未驗證。
- **Store 隔離**。遷移完成後直接用 `OnlineRoomStore(Connections)`，連同同一容器的獨立公開 `connect()`。測量窗口沒有 HTTP context、排程、另一玩家請求或重試，競爭案例明列的請求除外。需要啟動初始服務進行遷移時，在建立前提前先停服務。C77a 的受測連線入口失敗時，唯讀由另一正常連線進行。
- **身分**。A 小明、B 小華、C 小美，三個各自新建、互異的不透明 Bearer。Store 以對應 32 位元組憑證雜湊識別。HTTP 中 r、g、房碼與席位 id 取自 setup 回應或首次 Store 讀回；跨房用 r1、r2。直接 Store 資料所需的 r、g、會員值由測試端分配不同合法 UUID，房碼使用「STORE01」，第二房「NEWROOM2」。X 是測試端分配、未用於任一房間或棋局的 UUID。案例 body 以簡記表示 JSON，各整數型 operationId 簡記（例如 1）對應合法 UUID `00000000-0000-4000-8000-000000000001` 等，以十進位尾碼區分；同鍵保留相同原憑證、目標與原字串。Store 的摘要採該請求正規化的摘要，新目標／動作／輸入採對應摘要。
- **時間**。T0=`2026-12-13T00:00:00Z`，普通案例凍結在 T0。期限案例取 S=T0+40s，使用可控 Clock。Store 可用下列資料建立操作及公開 sync 取得各席表列時間；HTTP 全部透過原 Bearer sync 排出時間。在 T0 完成一手，兩席每隔最多 4 秒同步至各自的最後目標時間，包含該目標毫秒，之後停止該席同步。延續同步的席位在另一席到期前維持在線。S 組在命令前以 members 首讀確認精確時間和原席，棋局仍應為同一手。隔離 Store 案先讀過程僅做指定的 setup 同步，在截止命令窗口無其他寫入。對連續兩階段案例分別確認中間狀態，且不向到期席補送同步。
- **先手與欄座標**。後端統一固定該案例所指定先手，普通 HTTP 開局指定 B。凡期限案例有指定第 2 手當前席，準備時固定另一席為先手。AJ-01、AJ-02、AJ-03 及用這些步驟建立資料的頁面由 A 先手。事先核對參考抽籤值映射到正確席位，測試入口待證；系統產生的代碼及 ID 由回應取得。欄左至右 1–7，列由底到頂 1–6；快照 board 由頂列至底。
- **雙前景頁**。Playwright Chromium，各玩家使用獨立 BrowserContext，保留原 context 供原頁重整，另開 C 作未授權訪客。每案開始空白身分及資料，測速使用真本機網路、兩頁前景、同一單調時基，無注入延遲。AJ-02 才隔離 A 的網路並控制服務時鐘。
- **前端狀態**。初始 r1 是目前房，經 C31 的待建公開入口交付明列的兩份合法快照。另一房使用不同 r2。附帶欄位採同一組合法測試座位與資料，僅按案例改動。
- **競爭與遺失回應**。同步起跑指兩份請求的服務處理須有重疊證據；預先排定提交先後的情境，第一個結果須已確認且首讀之後再送第二個。遺失回應僅截斷回應交付給玩家，保留原服務端回應供同鍵比對。定時或其他客戶端可能干擾時按個案的首讀窗口及限制判讀。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| 一席 HTTP 等候房 | 小明（A），r、房碼、首席 | A POST rooms，暱稱「小明」，鍵 1 | US1 C01 之後 |
| 雙席 HTTP 等候房 | A 小明、B 小華，均未準備 | 一席 HTTP 等候房；B POST join 以原房碼、「小華」、鍵 2 | US1 C03 之後 |
| HTTP 空局 | 雙席、空盤、g | 雙席 HTTP 等候房；A、B 分別 POST ready，鍵 4、5，按案例選先手 | US1 C11 之後 |
| HTTP 一手局 | 第 1 欄底先手一顆 | HTTP 空局；先手 POST moves，鍵 6、g、第 1 手、欄 1。以案例所需第 2 手的另一席為先手 | US1 C14 之後 |
| HTTP 滿欄局 | 第 3 欄滿六顆，尚未終局 | HTTP 空局；B 先手，依序 POST moves，第 1–6 手均欄 3，鍵 6–11 | US1 C14 之後 |
| HTTP 直四前一手 | B 先手，第 1 欄 B 三顆，第 2 欄 A 三顆 | HTTP 空局；B 先手，依序 POST moves，欄 `1,2,1,2,1,2`，鍵 6–11 | US1 C14 之後 |
| HTTP 直四終局 | B 第七手勝，g 裁定為連四 | HTTP 直四前一手；B POST moves，g、第 7 手、欄 1、鍵 12 | US1 C25、C14 之後 |
| HTTP 已補位房 | 原 B 離開，小美（C）補位 | 雙席 HTTP 等候房；A POST ready 鍵 4，B POST leave 鍵 8；C 用同房碼和「小美」POST join，鍵 9 | US1 C33 之後 |
| HTTP 兩房同憑證 | A 在 r1、r2 各占首席，皆未準備 | A 分別 POST rooms，鍵 1 與 30，暱稱都為「小明」，保留兩個不同回應 | US1 C01 之後 |
| Store 單席等候房 | A 在 STORE01，未準備 | createRoom(r,STORE01,A,小明,AHash,T0)，members(r) 原樣讀回 | US2 C39 的資料建立邊界驗證之後可重用 |
| Store 一席已準備房 | A 準備、B 未準備 | Store 單席等候房；addMember(r,B,小華,YELLOW,BHash,T0)；ready(r,AHash,4,準備摘要,T0,固定 B) | US2 C77a 的 ready 資料組首次建立並以 members 驗證後 |
| Store 一手局 | r、g、兩名原席、欄 1 第 1 手 | createRoom、addMember 建立與 HTTP 一手局相同的兩人；createGame(r,g,指定先手,T0) 及 addMove(g,1,1) 建立前置棋步；members、savedGame、moves 核對兩席與原棋步，依案例指定時間安排首次及後續公開同步 | US2 C39 首案從「Store 隔離」及本表的公開建立步驟起，核對後供 C40 之後重用 |
| HTTP 一則訊息局 | HTTP 一手局，A 說「落子囉」，序號 1 | A POST messages，鍵 51，messageText 為「落子囉」；由有權席 GET messages | US3 C66 之後 |
| HTTP 兩則訊息局 | 同一手及兩人順序聊天 | HTTP 一則訊息局；B POST messages，鍵 52，messageText 為「知道了」，從 GET 保存比對序列 | US3 C66 之後 |

無同一案例引用的舊測試結果。前置若列到「同組」，重新建立相同可達狀態。案例路徑簡記 `/r/` 為將真實 roomId 放入合約路徑。「兩席仍在線」均指距最後確認小於 5 秒。

## 測試案例

### 比對方式

- 「同／維持」比較列出的欄位與輸入前的第一次可用觀測，含空值；JSON 收據整份比較鍵值，忽略物件欄位順序，訊息與棋步陣列逐筆按順序比較。覆核棋盤比較全部 42 格與手數、當前席，底列座標轉為快照的最末列。
- 「只／恰好」比較元素及數量，若有明列順序則一併比較。有效席的集合依會員 id 比較，GET 訊息按序號比較。 「不含」查整份錯誤回應或指定畫面中的受保護資料；「空／無值」按合約使用 null、空清單或公開方法的空回傳。
- HTTP 拒絕以回應狀態及 code 比對，另獨立比較保存結果。Store 依公開回傳或例外確認接受／拒絕，以及唯讀結果；計畫不假定 Store 例外名稱與 HTTP code 一一對應。
- 訊息文字逐 Unicode 碼位等值，保留空白與符號；計算長度亦以碼位。畫面按 UI §4–5 的文字原文、指名角色、欄位禁用狀態及可見盤面比對。時鐘比 UTC 時刻，C32 比較毫秒差，邊界含等號。

### US1 與朋友從建房玩到終局

45 案，以以下出現次序開發。

#### C01 暱稱建房未正確配置首席

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms
- **意圖**：防止暱稱建房未正確配置首席。
- **前置條件**：環境「資料庫、身分、時間」
- **輸入**：A {operationId:1,nickname:"小明"}
- **觀測通道**：HTTP 回應；緊接 Store.members(r)、savedGame(r) 唯讀
- **預期輸出**：201；room.status=waiting、房碼為回應產生的非空 code；members 恰好小明，youMemberId 等於首席 id；同一席可從 Store 讀回
- **必須不變**：無。空庫建房前沒有此房或席位
- **預期 Red**：回 201 但首次讀回沒有小明有效席
- **需求依據**：FR-001 FR-015 US1-1

#### C02 建房重送另建房

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms
- **意圖**：防止建房重送另建房。
- **前置條件**：環境「資料庫、身分」；首次建房依 Fixture「一席 HTTP 等候房」的輸入，服務端可保留回應供比對
- **輸入**：A 的首次建房成功後截斷回應交付，A 原樣重送 {operationId:1,nickname:"小明"}
- **觀測通道**：HTTP 回應；緊接 Store.members(r)、savedGame(r) 唯讀
- **預期輸出**：仍為 201，完整收據、房碼、房間 id 及首席 id 同首次
- **必須不變**：首房的有效席位和暱稱同首次
- **預期 Red**：重送回不同 room.id
- **需求依據**：FR-016

#### C03 有效房碼未配第二席

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/join
- **意圖**：防止有效房碼未配第二席。
- **前置條件**：Fixture「一席 HTTP 等候房」
- **輸入**：B {operationId:2,code:房碼,nickname:"小華"}
- **觀測通道**：HTTP 回應；緊接 Store.members(r)、savedGame(r) 唯讀
- **預期輸出**：201；room.id=r，第二席是小華且 id 與顏色均異於小明；首讀恰好兩席
- **必須不變**：小明原席、id 與暱稱
- **預期 Red**：小華獲 201 卻分配同顏色
- **需求依據**：FR-001 US1-1

#### C04 等候房接受第三席

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/join
- **意圖**：防止等候房接受第三席。
- **前置條件**：Fixture「雙席 HTTP 等候房」
- **輸入**：C {operationId:3,code:房碼,nickname:"小美"}
- **觀測通道**：HTTP 回應；緊接 Store.members(r)、savedGame(r) 唯讀
- **預期輸出**：409，code=ROOM_FULL
- **必須不變**：有效席位、暱稱、準備狀態及各席最後在線同輸入前
- **預期 Red**：回 201 或首讀出現第三席
- **需求依據**：FR-002 US1-2

#### C06 兩個入房競爭者共享一個空位

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/join
- **意圖**：防止兩個入房競爭者共享一個空位。
- **前置條件**：Fixture「一席 HTTP 等候房」
- **輸入**：B {operationId:2,code:房碼,nickname:"小華"} 與 C {operationId:3,code:房碼,nickname:"小美"} 各一次且重疊
- **觀測通道**：HTTP 回應；緊接 Store.members(r)、savedGame(r) 唯讀
- **預期輸出**：回應集合恰好一筆 201、一筆 409 ROOM_FULL；首讀恰好小明和 201 收據的會員
- **必須不變**：小明的原席與暱稱
- **預期 Red**：兩筆 201
- **需求依據**：FR-002 FR-016

#### C07 同一入房操作重疊時重複配置

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/join
- **意圖**：防止同一入房操作重疊時重複配置。
- **前置條件**：Fixture「一席 HTTP 等候房」
- **輸入**：B 同時兩次 {operationId:2,code:房碼,nickname:"小華"}
- **觀測通道**：HTTP 回應；緊接 Store.members(r)、savedGame(r) 唯讀
- **預期輸出**：皆為 201，收據相同；首讀恰好小明、小華各一席
- **必須不變**：小明的原席與暱稱
- **預期 Red**：兩回應的 memberId 不同
- **需求依據**：FR-016

#### C10 第一席準備提早開局

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/r/ready
- **意圖**：防止第一席準備提早開局。
- **前置條件**：Fixture「雙席 HTTP 等候房」
- **輸入**：A {operationId:4}
- **觀測通道**：HTTP 回應；緊接 Store.members(r)、savedGame(r) 唯讀
- **預期輸出**：200；A.ready=true、B.ready=false；room.game=null 且 savedGame 無值
- **必須不變**：兩席 id、顏色和暱稱
- **預期 Red**：只一席準備即有棋局
- **需求依據**：FR-003 US1-3

#### C11 兩席準備重疊時重複開局

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/r/ready
- **意圖**：防止兩席準備重疊時重複開局。
- **前置條件**：Fixture「雙席 HTTP 等候房」
- **輸入**：A {operationId:4} 與 B {operationId:5} 重疊；首手固定 B
- **觀測通道**：HTTP 回應；緊接 Store.members(r)、savedGame(r) 唯讀
- **預期輸出**：皆 200；至少一份快照有棋局且每個出現的棋局 id 同首讀；唯一空盤有 42 個空格，moveCount=0、turnNumber=1、firstMemberId=currentMemberId=B；首讀兩席已準備
- **必須不變**：席位 id、顏色、暱稱
- **預期 Red**：兩個回應含不同棋局 id
- **需求依據**：FR-003 FR-016 US1-3

#### C12a 準備重送更換收據

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/r/ready
- **意圖**：防止準備重送更換收據。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：B 原樣重送 {operationId:5}
- **觀測通道**：HTTP 回應；緊接 Store.members(r)、savedGame(r) 唯讀
- **預期輸出**：200，完整收據同 B 首次準備；只有原棋局 id、同空盤
- **必須不變**：席位、準備旗標及原空棋局
- **預期 Red**：重送收據指向不同棋局
- **需求依據**：FR-003 FR-016 US1-3

#### C12b 開局後另鍵準備更換棋局

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/r/ready
- **意圖**：防止開局後另鍵準備更換棋局。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：A {operationId:6}
- **觀測通道**：HTTP 回應；緊接 Store.members(r)、savedGame(r) 唯讀
- **預期輸出**：200，唯一棋局為 g，空盤及先手不變
- **必須不變**：原席位及原棋局
- **預期 Red**：首讀棋局 id 被更換
- **需求依據**：FR-003 US1-3

#### C13 房外人可以準備

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/r/ready
- **意圖**：防止房外人可以準備。
- **前置條件**：Fixture「雙席 HTTP 等候房」
- **輸入**：C {operationId:4}
- **觀測通道**：HTTP 回應；緊接 Store.members(r)、savedGame(r) 唯讀
- **預期輸出**：403，code=ROOM_FORBIDDEN；回應無房內快照
- **必須不變**：有效席位、暱稱、準備狀態及各席最後在線同輸入前；仍未開局
- **預期 Red**：C 使任一席 ready=true
- **需求依據**：FR-016

#### C24 未開局可寫棋步

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/r/moves
- **意圖**：防止未開局可寫棋步。
- **前置條件**：Fixture「雙席 HTTP 等候房」
- **輸入**：A {operationId:6, gameId:測試端未使用的合法 UUID X, turnNumber:1, columnNumber:1}
- **觀測通道**：HTTP 回應；緊接 Store.members(r)、savedGame(r) 唯讀
- **預期輸出**：409，code=GAME_UNAVAILABLE
- **必須不變**：有效席位、暱稱、準備狀態及各席最後在線同輸入前；仍無棋局
- **預期 Red**：未開局收到 200
- **需求依據**：合約 playMove

#### C25 直連四裁定錯誤

- **類型**：TDD Slice
- **介面／seam**：B2 公開領域規則 OnlineRoom.play／snapshot
- **意圖**：防止直連四裁定錯誤。
- **前置條件**：環境「身分」；以公開建構子重播下列最後一手前的欄序
- **輸入**：OnlineRoom(g, Side(B,yellow), Side(A,red), [1,2,1,2,1,2]) 後，play(B, 7, 1)
- **觀測通道**：play 回傳與其後 snapshot()
- **預期輸出**：最後棋步 turnNumber=7、columnNumber=1、rowNumber=4；moveCount=7，result=connect_four、winnerMemberId=B；currentMemberId、turnNumber 均 null
- **必須不變**：既有棋子位置與顏色、棋局 id、先手 B
- **預期 Red**：最後一手後仍為 in_progress
- **需求依據**：FR-006 US1-6

#### C26 橫連四裁定錯誤

- **類型**：TDD Slice
- **介面／seam**：B2 公開領域規則 OnlineRoom.play／snapshot
- **意圖**：防止橫連四裁定錯誤。
- **前置條件**：環境「身分」；以公開建構子重播下列最後一手前的欄序
- **輸入**：OnlineRoom(g, Side(B,yellow), Side(A,red), [1,1,2,2,3,3]) 後，play(B, 7, 4)
- **觀測通道**：play 回傳與其後 snapshot()
- **預期輸出**：最後棋步 turnNumber=7、columnNumber=4、rowNumber=1；moveCount=7，result=connect_four、winnerMemberId=B；currentMemberId、turnNumber 均 null
- **必須不變**：既有棋子位置與顏色、棋局 id、先手 B
- **預期 Red**：最後一手後仍為 in_progress
- **需求依據**：FR-006 US1-6

#### C27 兩方向斜連四裁定錯誤

- **類型**：TDD Slice
- **介面／seam**：B2 公開領域規則 OnlineRoom.play／snapshot
- **意圖**：防止兩方向斜連四裁定錯誤。
- **前置條件**：環境「身分」；以公開建構子重播下列最後一手前的欄序
- **輸入**：OnlineRoom(g, Side(B,yellow), Side(A,red), [5,6,6,6,7,7,4,5,4,1,5,4]) 後，play(B, 13, 4)；鏡射組 OnlineRoom(g, Side(B,yellow), Side(A,red), [3,2,2,2,1,1,4,3,4,7,3,4]) 後，play(B, 13, 4)
- **觀測通道**：play 回傳與其後 snapshot()
- **預期輸出**：最後棋步 turnNumber=13、columnNumber=4（鏡射組 4）、rowNumber=4；moveCount=13，result=connect_four、winnerMemberId=B；currentMemberId、turnNumber 均 null
- **必須不變**：既有棋子位置與顏色、棋局 id、先手 B
- **預期 Red**：最後一手後仍為 in_progress
- **需求依據**：FR-006 US1-6

#### C28 滿盤無連四裁定錯誤

- **類型**：TDD Slice
- **介面／seam**：B2 公開領域規則 OnlineRoom.play／snapshot
- **意圖**：防止滿盤無連四裁定錯誤。
- **前置條件**：環境「身分」；以公開建構子重播下列最後一手前的欄序
- **輸入**：OnlineRoom(g, Side(B,yellow), Side(A,red), [4,4,6,7,7,5,6,3,7,6,4,6,4,7,4,4,5,1,3,7,1,6,2,1,7,3,2,2,6,3,5,3,2,2,3,1,1,2,1,5,5]) 後，play(A, 42, 5)
- **觀測通道**：play 回傳與其後 snapshot()
- **預期輸出**：最後棋步 turnNumber=42、columnNumber=5、rowNumber=6；moveCount=42，result=draw、winnerMemberId=null；currentMemberId、turnNumber 均 null
- **必須不變**：既有棋子位置與顏色、棋局 id、先手 B
- **預期 Red**：最後一手後仍為 in_progress
- **需求依據**：FR-006 US1-6

#### C29 滿盤同手連四裁定錯誤

- **類型**：TDD Slice
- **介面／seam**：B2 公開領域規則 OnlineRoom.play／snapshot
- **意圖**：防止滿盤同手連四裁定錯誤。
- **前置條件**：環境「身分」；以公開建構子重播下列最後一手前的欄序
- **輸入**：OnlineRoom(g, Side(B,yellow), Side(A,red), [7,3,4,3,6,1,4,6,2,2,6,5,1,7,4,1,1,6,5,4,1,1,2,2,4,2,7,2,3,4,6,7,7,5,5,5,6,3,5,7,3]) 後，play(A, 42, 3)
- **觀測通道**：play 回傳與其後 snapshot()
- **預期輸出**：最後棋步 turnNumber=42、columnNumber=3、rowNumber=6；moveCount=42，result=connect_four、winnerMemberId=A；currentMemberId、turnNumber 均 null
- **必須不變**：既有棋子位置與顏色、棋局 id、先手 B
- **預期 Red**：最後一手後仍為 in_progress，或誤判 draw
- **需求依據**：FR-006 US1-6

#### C14 合法行棋沒有依重力落子換手

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/r/moves
- **意圖**：防止合法行棋沒有依重力落子換手。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：B {operationId:6, gameId:g, turnNumber:1, columnNumber:1}
- **觀測通道**：操作回應；其後立即以 Store.savedGame(r)、moves(g)、members(r) 唯讀，無其他房內請求
- **預期輸出**：200；收據棋步是 (第 1 手, 欄 1, 底列 1, B 色)，同房棋局加一顆；moveCount=1、turnNumber=2、currentMemberId=A；Store 首讀同棋步
- **必須不變**：房間、座位、先手與原棋局 id
- **預期 Red**：棋子落在第 2 列或下一手仍由 B
- **需求依據**：FR-004 FR-005 US1-4

#### C15 非當前席行棋成功

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/r/moves
- **意圖**：防止非當前席行棋成功。
- **前置條件**：Fixture「HTTP 一手局」
- **輸入**：B {operationId:7, gameId:g, turnNumber:2, columnNumber:2}
- **觀測通道**：操作回應；其後立即以 Store.savedGame(r)、moves(g)、members(r) 唯讀，無其他房內請求
- **預期輸出**：409，code=WRONG_TURN
- **必須不變**：棋局識別、既有棋步與手數同輸入前；裁定與勝方同輸入前
- **預期 Red**：回 200 或首讀新增棋步
- **需求依據**：FR-005 US1-5

#### C16 過時棋局與手數可以落子

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/r/moves
- **意圖**：防止過時棋局或手數可以落子。
- **前置條件**：Fixture「HTTP 一手局」
- **輸入**：A {operationId:7, gameId:g, turnNumber:1, columnNumber:2}；另以 A {operationId:7, gameId:X, turnNumber:2, columnNumber:2}（未使用 UUID）
- **觀測通道**：操作回應；其後立即以 Store.savedGame(r)、moves(g)、members(r) 唯讀，無其他房內請求
- **預期輸出**：409，code=STALE_TURN
- **必須不變**：棋局識別、既有棋步與手數同輸入前；裁定與勝方同輸入前
- **預期 Red**：回 200 或首讀新增棋步
- **需求依據**：FR-005 US1-5

#### C17 滿欄仍可加棋

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/r/moves
- **意圖**：防止滿欄仍可加棋。
- **前置條件**：Fixture「HTTP 滿欄局」
- **輸入**：B {operationId:12, gameId:g, turnNumber:7, columnNumber:3}
- **觀測通道**：操作回應；其後立即以 Store.savedGame(r)、moves(g)、members(r) 唯讀，無其他房內請求
- **預期輸出**：409，code=COLUMN_FULL
- **必須不變**：棋局識別、既有棋步與手數同輸入前；裁定與勝方同輸入前
- **預期 Red**：回 200 或首讀新增棋步
- **需求依據**：FR-005 US1-5

#### C18 越界欄仍可選

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/r/moves
- **意圖**：防止越界欄仍可選。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：B {operationId:6, gameId:g, turnNumber:1, columnNumber:0}；另以欄 8
- **觀測通道**：操作回應；其後立即以 Store.savedGame(r)、moves(g)、members(r) 唯讀，無其他房內請求
- **預期輸出**：400，code=INVALID_COLUMN
- **必須不變**：棋局識別、既有棋步與手數同輸入前；裁定與勝方同輸入前
- **預期 Red**：回 200 或首讀新增棋步
- **需求依據**：FR-005 US1-5

#### C19 終局被新落子覆寫

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/r/moves
- **意圖**：防止終局被新落子覆寫。
- **前置條件**：Fixture「HTTP 直四終局」
- **輸入**：A {operationId:13, gameId:g, turnNumber:8, columnNumber:4}
- **觀測通道**：操作回應；其後立即以 Store.savedGame(r)、moves(g)、members(r) 唯讀，無其他房內請求
- **預期輸出**：409，code=GAME_FINISHED
- **必須不變**：棋局識別、既有棋步與手數同輸入前；裁定與勝方同輸入前
- **預期 Red**：回 200 或首讀新增棋步
- **需求依據**：FR-005 FR-006 FR-016 US1-5

#### C20 房外憑證可落子

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/r/moves
- **意圖**：防止房外憑證可落子。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：C {operationId:6, gameId:g, turnNumber:1, columnNumber:1}
- **觀測通道**：操作回應；其後立即以 Store.savedGame(r)、moves(g)、members(r) 唯讀，無其他房內請求
- **預期輸出**：403，code=ROOM_FORBIDDEN
- **必須不變**：棋局識別、既有棋步與手數同輸入前；裁定與勝方同輸入前
- **預期 Red**：回 200 或首讀新增棋步
- **需求依據**：FR-016

#### C21a 重疊重送同一棋步生效兩次

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/r/moves
- **意圖**：防止重疊重送同一棋步生效兩次。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：B 同時兩份 {operationId:6, gameId:g, turnNumber:1, columnNumber:1}
- **觀測通道**：操作回應；其後立即以 Store.savedGame(r)、moves(g)、members(r) 唯讀，無其他房內請求
- **預期輸出**：兩回應皆 200 且完整收據相同；只有第 1 手 (1,1,1,B 色)，下一手是 A 的第 2 手；Store 首讀只有該棋步。
- **必須不變**：棋局 id、兩席、先手
- **預期 Red**：首讀多於一顆或兩次換手
- **需求依據**：FR-016 SC-003

#### C21b 回應遺失後的原棋步重送再次生效

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/r/moves
- **意圖**：防止回應遺失後的原棋步重送再次生效。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：B {operationId:6, gameId:g, turnNumber:1, columnNumber:1} 已確認，阻斷首次回應交付，原樣重送
- **觀測通道**：操作回應；其後立即以 Store.savedGame(r)、moves(g)、members(r) 唯讀，無其他房內請求
- **預期輸出**：重送 200 及同原收據；仍只有第 1 手 (1,1,1,B)，下一手為 A 的第 2 手
- **必須不變**：首次已確認的棋步及下一手
- **預期 Red**：重送後增加第 2 顆棋
- **需求依據**：FR-016

#### C22 同回合兩個新操作皆確認

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/r/moves
- **意圖**：防止同回合兩個新操作皆確認。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：B 重疊送 {operationId:6, gameId:g, turnNumber:1, columnNumber:1} 和 {operationId:7, gameId:g, turnNumber:1, columnNumber:2}
- **觀測通道**：操作回應；其後立即以 Store.savedGame(r)、moves(g)、members(r) 唯讀，無其他房內請求
- **預期輸出**：恰一筆 200 和一筆拒絕；首讀只有 200 收據對應的棋步，下一手 A
- **必須不變**：空盤原有的棋局 id、兩席與先手
- **預期 Red**：兩請求同為 200
- **需求依據**：FR-005 FR-016

#### C23a 終局手重送改寫裁定

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/r/moves
- **意圖**：防止終局手重送改寫裁定。
- **前置條件**：Fixture「HTTP 直四終局」
- **輸入**：B 原樣重送 {operationId:12, gameId:g, turnNumber:7, columnNumber:1}
- **觀測通道**：操作回應；其後立即以 Store.savedGame(r)、moves(g)、members(r) 唯讀，無其他房內請求
- **預期輸出**：200 同原完整收據，連四勝者 B 且首讀只有七手
- **必須不變**：棋局識別、既有棋步與手數同輸入前；連四結果與勝者
- **預期 Red**：重送的 receipt.move 或勝方不同
- **需求依據**：FR-006 FR-016

#### C09 已開局可用房碼取代舊席

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/join
- **意圖**：防止已開局可用房碼取代舊席。
- **前置條件**：Fixture「HTTP 空局」；另一組 Fixture「HTTP 直四終局」
- **輸入**：C {operationId:14,code:房碼,nickname:"小美"}
- **觀測通道**：HTTP 回應；緊接 Store.members(r)、savedGame(r) 唯讀
- **預期輸出**：409，code=ROOM_UNAVAILABLE
- **必須不變**：有效席位、暱稱、準備狀態及各席最後在線同輸入前；原棋局及裁定
- **預期 Red**：201 或原有效席被取代
- **需求依據**：FR-011

#### C30 雙方同步取得不同的盤面

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/r/sync
- **意圖**：防止雙方同步取得不同的盤面。
- **前置條件**：Fixture「HTTP 一手局」
- **輸入**：A、B 分別以原 Bearer 對 r 同步，無 body；期間無落子
- **觀測通道**：兩份 HTTP 快照
- **預期輸出**：皆 200，同一 game.id、盤面第 1 欄底列一顆 B 色、moveCount=1、turnNumber=2、currentMemberId=A；youMemberId 各是請求席
- **必須不變**：棋局識別、既有棋步與手數同輸入前、原席位 id 與顏色
- **預期 Red**：B 的快照手數為 0 或 currentMemberId 不等於 A
- **需求依據**：FR-004 US1-4

#### C33 等候房離開後未釋位清除準備

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/r/leave；B1 POST /api/online/rooms/join
- **意圖**：防止等候房離開後未釋位清除準備。
- **前置條件**：Fixture「雙席 HTTP 等候房」；A 先 POST /api/online/rooms/r/ready {operationId:4}
- **輸入**：B {operationId:8}；首次唯讀後 C POST /api/online/rooms/join {operationId:9,code:房碼,nickname:"小美"}
- **觀測通道**：HTTP 回應；緊接 Store.members(r)、savedGame(r) 唯讀；補位回應及第二次 members(r)
- **預期輸出**：離開 200；首次僅剩 A 且 ready=false；補位 201，小美占 B 釋出的顏色
- **必須不變**：A 的會員 id、房碼及顏色
- **預期 Red**：首讀仍有 B 或 A 仍已準備
- **需求依據**：FR-007 US1-7

#### C34 等候房最後一席離開後房碼仍有效

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/r/leave；B1 POST /api/online/rooms/join
- **意圖**：防止等候房最後一席離開後房碼仍有效。
- **前置條件**：Fixture「一席 HTTP 等候房」
- **輸入**：A {operationId:8}；首次唯讀後 C POST /api/online/rooms/join {operationId:9,code:舊房碼,nickname:"小美"}
- **觀測通道**：HTTP 回應；緊接 Store.members(r)、savedGame(r) 唯讀；加入 HTTP 回應
- **預期輸出**：離開 200，首讀無有效席，加入 404 ROOM_NOT_FOUND
- **必須不變**：無。最後一席應移除，該房無棋局可比對
- **預期 Red**：用原房碼入房得到 201
- **需求依據**：FR-007 US1-7

#### C05 無效房碼可加入

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/join
- **意圖**：防止無效房碼可加入。
- **前置條件**：環境「資料庫」的空庫；關房組另用 Fixture「一席 HTTP 等候房」，A 按 C34 用鍵 8 離開關房
- **輸入**：C {operationId:3,code:"MISSING1"（空庫）或關房原碼,nickname:"小美"}
- **觀測通道**：HTTP 回應；關房組首讀 members(r)
- **預期輸出**：404，code=ROOM_NOT_FOUND；關房組有效席位清單仍空
- **必須不變**：空庫組無可讀房；關房組有效席位仍為空
- **預期 Red**：任一資料組回 201
- **需求依據**：FR-002 FR-007 US1-2

#### C35 離開重送移除補位玩家

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/r/leave
- **意圖**：防止離開重送移除補位玩家。
- **前置條件**：Fixture「HTTP 已補位房」
- **輸入**：B 原樣 {operationId:8}
- **觀測通道**：離開重送 HTTP 回應；隨即 Store.members(r)、savedGame(r) 唯讀
- **預期輸出**：200 且原收據相同、room=null
- **必須不變**：有效席位、暱稱、準備狀態及各席最後在線同輸入前
- **預期 Red**：首讀補位的小美消失
- **需求依據**：FR-016

#### C08a 重用操作鍵改輸入後仍生效

- **類型**：TDD Slice
- **介面／seam**：B1 HTTP 建房／準備；D1 members
- **意圖**：防止重用操作鍵改輸入後仍生效。
- **前置條件**：Fixture「一席 HTTP 等候房」
- **輸入**：A POST /api/online/rooms {operationId:1,nickname:"小明修改"}
- **觀測通道**：HTTP 回應；緊接 Store.members(r)、savedGame(r) 唯讀
- **預期輸出**：409，code=OPERATION_CONFLICT
- **必須不變**：有效席位、暱稱、準備狀態及各席最後在線同輸入前
- **預期 Red**：同鍵改用的請求成功且新效果可讀
- **需求依據**：FR-016

#### C08b 重用操作鍵改動作後仍生效

- **類型**：TDD Slice
- **介面／seam**：B1 HTTP 建房／準備；D1 members
- **意圖**：防止重用操作鍵改動作後仍生效。
- **前置條件**：Fixture「一席 HTTP 等候房」
- **輸入**：A POST /api/online/rooms/r/ready {operationId:1}
- **觀測通道**：HTTP 回應；緊接 Store.members(r)、savedGame(r) 唯讀
- **預期輸出**：409，code=OPERATION_CONFLICT
- **必須不變**：有效席位、暱稱、準備狀態及各席最後在線同輸入前；仍無棋局
- **預期 Red**：同鍵改用的請求成功且新效果可讀
- **需求依據**：FR-016

#### C08c 重用操作鍵改目標房間後仍生效

- **類型**：TDD Slice
- **介面／seam**：B1 HTTP 建房／準備；D1 members
- **意圖**：防止重用操作鍵改目標房間後仍生效。
- **前置條件**：Fixture「HTTP 兩房同憑證」
- **輸入**：A 已在 r1 POST ready {operationId:31}；以同一憑證與 body 對 r2 POST ready
- **觀測通道**：HTTP 回應；兩房的 members 及 savedGame
- **預期輸出**：409，code=OPERATION_CONFLICT
- **必須不變**：以對 r2 發出衝突命令前的兩房有效席、各自準備狀態及無棋局狀態
- **預期 Red**：同鍵改用的請求成功且新效果可讀
- **需求依據**：FR-016

#### C78 跨房同收據鍵重疊造成雙提交

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/r/ready；D1 members
- **意圖**：防止跨房同收據鍵重疊造成雙提交。
- **前置條件**：Fixture「HTTP 兩房同憑證」
- **輸入**：A 對 r1、r2 各送一次 {operationId:31} 且重疊；兩房都只有 A
- **觀測通道**：兩回應；隨即唯讀兩房 members、savedGame
- **預期輸出**：一個 200、一個 409 OPERATION_CONFLICT；200 的 receipt.roomId 對應唯一 ready=true 的房；敗方 ready=false
- **必須不變**：兩房有效席與無棋局狀態
- **預期 Red**：兩房都 ready=true
- **需求依據**：FR-016

#### AJ-01 從建房打到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2；B1、B2、B3
- **意圖**：保護從建房打到七手直連四的完整使用者路徑。
- **前置條件**：環境「雙前景頁」；本旅程先手固定 A，A=小明、B=小華
- **輸入**：

  1. A 在「線上雙人」輸入小明並點「建立房間」。
  2. B 在獨立頁選「線上雙人」，輸入小華及 A 畫面的房碼，點「加入房間」。
  3. A 點「準備」。
  4. B 點「準備」。
  5. A 點第 1 欄，等第 1 手確認。
  6. B 點第 2 欄，等第 2 手確認。
  7. A 點第 1 欄，等第 3 手確認。
  8. B 點第 2 欄，等第 4 手確認。
  9. A 點第 1 欄，等第 5 手確認。
  10. B 點第 2 欄，等第 6 手確認。
  11. A 點第 1 欄，等第 7 手確認。

- **觀測通道**：各步之後的獨立前景頁面上可讀的面板、狀態及可操作控制。
- **預期輸出**：

  1. A 看到系統產生的房碼、小明座位及「等待朋友加入」。
  2. 兩頁房碼相同，有小明與小華的不同座位。
  3. 兩頁只顯示小明已準備，仍沒有可行棋棋盤。
  4. 兩頁只有一局空盤及 0 手，A 顯示「輪到你了」，B 顯示「等待對手落子」，只有 A 可落子。
  5. 兩頁均為 1 手，第 1 欄底起 1 顆 A 色、第 2 欄底起 0 顆 B 色；僅 B 顯示「輪到你了」且可下棋。
  6. 兩頁均為 2 手，第 1 欄底起 1 顆 A 色、第 2 欄底起 1 顆 B 色；僅 A 顯示「輪到你了」且可下棋。
  7. 兩頁均為 3 手，第 1 欄底起 2 顆 A 色、第 2 欄底起 1 顆 B 色；僅 B 顯示「輪到你了」且可下棋。
  8. 兩頁均為 4 手，第 1 欄底起 2 顆 A 色、第 2 欄底起 2 顆 B 色；僅 A 顯示「輪到你了」且可下棋。
  9. 兩頁均為 5 手，第 1 欄底起 3 顆 A 色、第 2 欄底起 2 顆 B 色；僅 B 顯示「輪到你了」且可下棋。
  10. 兩頁均為 6 手，第 1 欄底起 3 顆 A 色、第 2 欄底起 3 顆 B 色；僅 A 顯示「輪到你了」且可下棋。
  11. 兩頁 7 手，同一盤，第 1 欄底起 4 顆 A 色、第 2 欄底起 3 顆 B 色；兩頁「小明獲勝」，全部落子欄停用。

- **必須不變**：加入後的同一房碼及兩人座位在每次準備和落子後保持
- **預期 Red**：第 7 手兩頁顯示不同勝方，或仍有可用欄
- **需求依據**：FR-001 FR-003 FR-004 FR-005 FR-006 SC-001 US1-1 US1-3 US1-4 US1-6

#### C31a 同房較低版本晚到造成盤面回退

- **類型**：TDD Slice
- **介面／seam**：F2 待建公開前端狀態協調入口 → 棋盤
- **意圖**：防止同房較低版本晚到造成盤面回退。
- **前置條件**：環境「前端狀態」；目前房 r1，先交付 revision=9、moveCount=2、B 色在欄 1 底、A 色在欄 2 底，輪 B
- **輸入**：交付 同房 revision=8，moveCount=1，B 色在欄 1 底，currentMemberId=A；觀看 B 頁
- **觀測通道**：公開可讀狀態及 F2 棋盤和按鈕
- **預期輸出**：保留 r1 revision=9、兩手、兩原落點、輪 B，B 欄位可用
- **必須不變**：r1 各席與兩手盤面及控制
- **預期 Red**：手數回退或 B 可用欄被停用
- **需求依據**：FR-004 US1-4

#### C31b 上一房回應晚到造成盤面回退

- **類型**：TDD Slice
- **介面／seam**：F2 待建公開前端狀態協調入口 → 棋盤
- **意圖**：防止上一房回應晚到造成盤面回退。
- **前置條件**：環境「前端狀態」；目前房 r1，先交付 revision=9、moveCount=2、B 色在欄 1 底、A 色在欄 2 底，輪 B
- **輸入**：交付 舊房 r2 revision=12，moveCount=0，currentMemberId=A；觀看 B 頁
- **觀測通道**：公開可讀狀態及 F2 棋盤和按鈕
- **預期輸出**：保留 r1 revision=9、兩手、兩原落點、輪 B，B 欄位可用
- **必須不變**：r1 各席與兩手盤面及控制
- **預期 Red**：手數回退或 B 可用欄被停用
- **需求依據**：FR-004 US1-4

#### C32 對手看到首手超過兩秒

- **類型**：TDD Slice
- **介面／seam**：F2 真雙頁；B3
- **意圖**：防止對手看到首手超過兩秒。
- **前置條件**：環境「雙前景頁」；用 AJ-01 步驟 1–4 建空局，固定 A 先手，無額外延遲
- **輸入**：A 點第 1 欄一次
- **觀測通道**：A 收到成功確認時刻至 B 首次同時看見 (1,1,A 色)、一手且 B 顯示「輪到你了」的同一單調時基差
- **預期輸出**：一次測量差值 ≤2000ms，B 欄位可用
- **必須不變**：原房碼與兩席
- **預期 Red**：2001ms 才同時看到棋步與新回合
- **需求依據**：NFR-001 SC-002 US1-4

#### C74 同機雙人未輪替

- **類型**：TDD Slice
- **介面／seam**：F1 模式選單、F2 棋盤
- **意圖**：防止同機雙人未輪替。
- **前置條件**：環境「雙前景頁」；獨立單頁開始
- **輸入**：選「同機雙人」；依序點第 1 欄兩次
- **觀測通道**：棋盤各格棋色、回合及欄控制
- **預期輸出**：第 1 欄底兩列依序紅黃，輪紅方
- **必須不變**：仍在所選模式與同一 7×6 棋盤
- **預期 Red**：兩顆同色
- **需求依據**：FR-017 US1-8

#### C75 人機對戰未正常應手

- **類型**：TDD Slice
- **介面／seam**：F1 模式選單、F2 棋盤
- **意圖**：防止人機對戰未正常應手。
- **前置條件**：環境「雙前景頁」；獨立單頁開始
- **輸入**：選「人機對戰」；玩家點第 4 欄一次
- **觀測通道**：棋盤各格棋色、回合及欄控制
- **預期輸出**：第 4 欄底先出現玩家棋子；電腦回合欄控制停用，電腦加一棋後輪回玩家
- **必須不變**：仍在所選模式與同一 7×6 棋盤
- **預期 Red**：電腦走棋期間仍可落子
- **需求依據**：FR-017 US1-8

#### C76 線上房間與棋盤的色彩字體偏離設計

- **類型**：TDD Slice
- **介面／seam**：F1、F2
- **意圖**：防止線上房間與棋盤的色彩字體偏離設計。
- **前置條件**：環境「雙前景頁」；以 AJ-01 步驟 1–2 到等候
- **輸入**：A、B 點「準備」，先手點第 1 欄，後手點第 2 欄
- **觀測通道**：等候及對局頁的可見背景、面板、棋色及計算出的字體族
- **預期輸出**：背景 #0B1630、棋盤面板 #15294B、紅棋 #F76472、黃棋 #FFD15C，字體族順序為 system-ui、-apple-system、BlinkMacSystemFont、sans-serif
- **必須不變**：房碼和兩席；深藍背景及字體跨等候到開局一致
- **預期 Red**：棋色或系統字體族偏離 UI §2
- **需求依據**：FR-018 US1-8

### US2 離線後在期限內續局

52 案，以以下出現次序開發。

#### C39 4.999 秒被提早當成暫離

- **類型**：TDD Slice
- **介面／seam**：D2、D3 Store.play
- **意圖**：防止4.999 秒被提早當成暫離。
- **前置條件**：環境「Store 隔離、資料庫、時間」；按 Fixtures 中「Store 一手局」列的公開操作建立並首次核對該資料；S 時 members 首讀 A.lastSeenAt=S−4.999s、B.lastSeenAt=S−4s，第 2 手輪 B
- **輸入**：play(r,BHash,21,該棋步請求摘要,g,2,2,S)
- **觀測通道**：回傳／拒絕；操作結束立即、在其它寫入前，Store.savedGame(r)、moves(g)、members(r) 首讀
- **預期輸出**：接受第 2 手到第 2 欄底，savedGame 兩手且無終局，快照輪 A
- **必須不變**：棋局 id、原棋步、兩席及兩個最後在線
- **預期 Red**：被暫停拒絕或仍只存第 1 手
- **需求依據**：FR-005 FR-009 FR-010 US2-2

#### C40 暫離門檻已到仍接受行棋

- **類型**：TDD Slice
- **介面／seam**：D2、D3 Store.play
- **意圖**：防止暫離門檻已到仍接受行棋。
- **前置條件**：Fixture「Store 一手局」；S 時 members 首讀 A.lastSeenAt=S−5s、B.lastSeenAt=S−4s，第 2 手輪 B；另一組 A=S−10s
- **輸入**：play(r,BHash,21,該棋步請求摘要,g,2,2,S)
- **觀測通道**：回傳／拒絕；操作結束立即、在其它寫入前，Store.savedGame(r)、moves(g)、members(r) 首讀
- **預期輸出**：以暫停理由拒絕；首讀 savedGame 結果仍 in_progress、winner=null
- **必須不變**：棋局識別、既有棋步與手數同輸入前；兩席繼續有效，A、B 最後在線同輸入前
- **預期 Red**：首讀多一棋步
- **需求依據**：FR-009 US2-2

#### C41 到期前原身分不能續回原回合

- **類型**：TDD Slice
- **介面／seam**：D3 Store.sync
- **意圖**：防止到期前原身分不能續回原回合。
- **前置條件**：Fixture「Store 一手局」；S 時 members 首讀 A.lastSeenAt=S−29.999s、B.lastSeenAt=S−4s，第 2 手輪 B
- **輸入**：sync(r,AHash,Clock@S)
- **觀測通道**：回傳／拒絕；操作結束立即、在其它寫入前，Store.savedGame(r)、moves(g)、members(r) 首讀
- **預期輸出**：A 原會員 id 返回，room.status=playing；A.lastSeenAt=S；保留棋局、先手與一手，重播下一手仍為 B
- **必須不變**：B 的時間、兩席與原棋步
- **預期 Red**：以到期拒絕續期或替換 A 的座位
- **需求依據**：FR-010 FR-011 US2-3

#### C42 未到期暫離者行棋被當成續期

- **類型**：TDD Slice
- **介面／seam**：D2、D3 Store.play
- **意圖**：防止未到期暫離者行棋被當成續期。
- **前置條件**：Fixture「Store 一手局」；S 時 members 首讀 A.lastSeenAt=S−10s、B.lastSeenAt=S−4s，第 2 手輪 A
- **輸入**：play(r,AHash,21,該棋步請求摘要,g,2,2,S)
- **觀測通道**：回傳／拒絕；操作結束立即、在其它寫入前，Store.savedGame(r)、moves(g)、members(r) 首讀
- **預期輸出**：以暫停理由拒絕；首讀 savedGame 結果仍 in_progress、winner=null
- **必須不變**：棋局識別、既有棋步與手數同輸入前；兩席繼續有效，A、B 最後在線同輸入前
- **預期 Red**：A.lastSeenAt 被推進至 S
- **需求依據**：FR-009 FR-010

#### C46D A 已到期而 B 在線時同步未保存逾時勝方

- **類型**：TDD Slice
- **介面／seam**：D1～D3 Store.sync
- **意圖**：防止A 已到期而 B 在線時同步未保存逾時勝方。
- **前置條件**：Fixture「Store 一手局」；S 時 members 首讀 A.lastSeenAt=S−30s、B.lastSeenAt=S−4s，第 2 手輪 B
- **輸入**：sync(r,AHash,Clock@S)
- **觀測通道**：回傳／拒絕；操作結束立即、在其它寫入前，Store.savedGame(r)、moves(g)、members(r) 首讀
- **預期輸出**：同步返回原會員 id 與 finished；首讀 savedGame 已保存 timeout 且勝者 B
- **必須不變**：棋局識別、既有棋步與手數同輸入前；兩席繼續有效，A、B 最後在線同輸入前
- **預期 Red**：首讀仍是 in_progress
- **需求依據**：FR-010 US2-4

#### C47D A 到期而 B 暫離時同步提前裁定

- **類型**：TDD Slice
- **介面／seam**：D1～D3 Store.sync
- **意圖**：防止A 到期而 B 暫離時同步提前裁定。
- **前置條件**：Fixture「Store 一手局」；S 時 members 首讀 A.lastSeenAt=S−30s、B.lastSeenAt=S−10s，第 2 手輪 B
- **輸入**：sync(r,AHash,Clock@S)
- **觀測通道**：回傳／拒絕；操作結束立即、在其它寫入前，Store.savedGame(r)、moves(g)、members(r) 首讀
- **預期輸出**：同步返回原會員 id 與 paused；首讀 savedGame 結果仍 in_progress、winner=null；等待以無裁定及席位時間觀測，若返回提供狀態則為 paused
- **必須不變**：棋局識別、既有棋步與手數同輸入前；兩席繼續有效，A、B 最後在線同輸入前
- **預期 Red**：替 B 提前判勝或更新 A 時間
- **需求依據**：FR-010 US2-4

#### C48D 資格尚存的 B 回來時未確定勝方

- **類型**：TDD Slice
- **介面／seam**：D1～D3 Store.sync
- **意圖**：防止資格尚存的 B 回來時未確定勝方。
- **前置條件**：Fixture「Store 一手局」；S 時 members 首讀 A.lastSeenAt=S−31s、B.lastSeenAt=S−10s，第 2 手輪 B；於 S−1s 送 A 同步確認 paused 及未裁定，S 時 B 仍未到期
- **輸入**：sync(r,BHash,Clock@S)
- **觀測通道**：回傳／拒絕；操作結束立即、在其它寫入前，Store.savedGame(r)、moves(g)、members(r) 首讀
- **預期輸出**：同步返回原會員 id 與 finished；首讀 savedGame 已保存 timeout 且勝者 B；B.lastSeenAt=S
- **必須不變**：棋局識別、既有棋步與手數同輸入前；A 的時間與原座位
- **預期 Red**：回來後仍停在 paused
- **需求依據**：FR-010 US2-4

#### C49D 兩席到期後同步未作廢

- **類型**：TDD Slice
- **介面／seam**：D1～D3 Store.sync
- **意圖**：防止兩席到期後同步未作廢。
- **前置條件**：Fixture「Store 一手局」；S 時 members 首讀 A.lastSeenAt=S−30s、B.lastSeenAt=S−30s，第 2 手輪 B；先後組令 A=S−31s、B=S−30s，於 S−1s 以 A 同步讀到 paused，且在 S 前 B 不返回
- **輸入**：sync(r,AHash,Clock@S)
- **觀測通道**：回傳／拒絕；操作結束立即、在其它寫入前，Store.savedGame(r)、moves(g)、members(r) 首讀
- **預期輸出**：同步返回原會員 id 與 finished；首讀 savedGame 已保存 void 且無勝者；同時與先後兩組各自得到相同作廢結果
- **必須不變**：棋局識別、既有棋步與手數同輸入前；兩席繼續有效，A、B 最後在線同輸入前
- **預期 Red**：仍等待或保存任一席勝利
- **需求依據**：FR-010 US2-4

#### C50D 裁定後原席同步改寫終局與期限

- **類型**：TDD Slice
- **介面／seam**：D1～D3 Store.sync
- **意圖**：防止裁定後原席同步改寫終局或期限。
- **前置條件**：Fixture「Store 一手局」；S 時 members 首讀 A.lastSeenAt=S−30s、B.lastSeenAt=S−4s，第 2 手輪 B；同一 S 先由 A 同步，首讀確立 timeout、勝者 B，再採本案讀回
- **輸入**：sync(r,AHash,Clock@S)
- **觀測通道**：回傳／拒絕；操作結束立即、在其它寫入前，Store.savedGame(r)、moves(g)、members(r) 首讀
- **預期輸出**：同步返回原會員 id 與 finished；首讀 savedGame 已保存 timeout 且勝者 B
- **必須不變**：棋局識別、既有棋步與手數同輸入前；兩席繼續有效，A、B 最後在線同輸入前；終局與勝方和同步前相同
- **預期 Red**：A.lastSeenAt 更新或勝方變更
- **需求依據**：FR-010 FR-015 US2-4

#### C52D 已到期的當前席可落子與漏存裁定

- **類型**：TDD Slice
- **介面／seam**：D1～D3 Store.play
- **意圖**：防止已到期的當前席可落子或漏存裁定。
- **前置條件**：Fixture「Store 一手局」；S 時 members 首讀 A.lastSeenAt=S−30s、B.lastSeenAt=S−4s，第 2 手輪 A
- **輸入**：play(r,AHash,21,該棋步請求摘要,g,2,2,S)
- **觀測通道**：回傳／拒絕；操作結束立即、在其它寫入前，Store.savedGame(r)、moves(g)、members(r) 首讀
- **預期輸出**：操作拒絕且無新棋步或席位效果；首讀 savedGame 已保存 timeout 且勝者 B
- **必須不變**：棋局識別、既有棋步與手數同輸入前；兩席繼續有效，A、B 最後在線同輸入前
- **預期 Red**：回應拒絕但首讀仍是 in_progress
- **需求依據**：FR-005 FR-010 FR-016 US2-4

#### C53D 仍在線的當前席在逾時終局落子

- **類型**：TDD Slice
- **介面／seam**：D1～D3 Store.play
- **意圖**：防止仍在線的當前席在逾時終局落子。
- **前置條件**：Fixture「Store 一手局」；S 時 members 首讀 A.lastSeenAt=S−30s、B.lastSeenAt=S−4s，第 2 手輪 B
- **輸入**：play(r,BHash,21,該棋步請求摘要,g,2,2,S)
- **觀測通道**：回傳／拒絕；操作結束立即、在其它寫入前，Store.savedGame(r)、moves(g)、members(r) 首讀
- **預期輸出**：操作拒絕且無新棋步或席位效果；首讀 savedGame 已保存 timeout 且勝者 B
- **必須不變**：棋局識別、既有棋步與手數同輸入前；兩席繼續有效，A、B 最後在線同輸入前
- **預期 Red**：保存棋步或首讀無逾時終局
- **需求依據**：FR-005 FR-010 US2-4

#### C54aD 待決時已到期的當前席可落子

- **類型**：TDD Slice
- **介面／seam**：D1～D3 Store.play
- **意圖**：防止待決時已到期的當前席可落子。
- **前置條件**：Fixture「Store 一手局」；S 時 members 首讀 A.lastSeenAt=S−30s、B.lastSeenAt=S−10s，第 2 手輪 A
- **輸入**：play(r,AHash,21,該棋步請求摘要,g,2,2,S)
- **觀測通道**：回傳／拒絕；操作結束立即、在其它寫入前，Store.savedGame(r)、moves(g)、members(r) 首讀
- **預期輸出**：操作拒絕且無新棋步或席位效果；首讀 savedGame 結果仍 in_progress、winner=null；等待以無裁定及席位時間觀測，若返回提供狀態則為 paused
- **必須不變**：棋局識別、既有棋步與手數同輸入前；兩席繼續有效，A、B 最後在線同輸入前
- **預期 Red**：A 取得成功棋步或裁定已確定
- **需求依據**：FR-005 FR-010 FR-016 US2-4

#### C54bD 待決時仍具資格的暫離席可落子

- **類型**：TDD Slice
- **介面／seam**：D1～D3 Store.play
- **意圖**：防止待決時仍具資格的暫離席可落子。
- **前置條件**：Fixture「Store 一手局」；S 時 members 首讀 A.lastSeenAt=S−30s、B.lastSeenAt=S−10s，第 2 手輪 B
- **輸入**：play(r,BHash,21,該棋步請求摘要,g,2,2,S)
- **觀測通道**：回傳／拒絕；操作結束立即、在其它寫入前，Store.savedGame(r)、moves(g)、members(r) 首讀
- **預期輸出**：操作拒絕且無新棋步或席位效果；首讀 savedGame 結果仍 in_progress、winner=null；等待以無裁定及席位時間觀測，若返回提供狀態則為 paused
- **必須不變**：棋局識別、既有棋步與手數同輸入前；兩席繼續有效，A、B 最後在線同輸入前
- **預期 Red**：落子被確認或 B 被當成已返回
- **需求依據**：FR-005 FR-009 FR-010 US2-4

#### C55D 雙方到期的落子未先保存作廢

- **類型**：TDD Slice
- **介面／seam**：D1～D3 Store.play
- **意圖**：防止雙方到期的落子未先保存作廢。
- **前置條件**：Fixture「Store 一手局」；S 時 members 首讀 A.lastSeenAt=S−30s、B.lastSeenAt=S−30s，第 2 手輪 B
- **輸入**：play(r,BHash,21,該棋步請求摘要,g,2,2,S)
- **觀測通道**：回傳／拒絕；操作結束立即、在其它寫入前，Store.savedGame(r)、moves(g)、members(r) 首讀
- **預期輸出**：操作拒絕且無新棋步或席位效果；首讀 savedGame 已保存 void 且無勝者
- **必須不變**：棋局識別、既有棋步與手數同輸入前；兩席繼續有效，A、B 最後在線同輸入前
- **預期 Red**：拒絕後首讀仍 in_progress
- **需求依據**：FR-005 FR-010 US2-4

#### C56D 已到期 A 的離開釋位與漏存裁定

- **類型**：TDD Slice
- **介面／seam**：D1～D3 Store.leave
- **意圖**：防止已到期 A 的離開釋位或漏存裁定。
- **前置條件**：Fixture「Store 一手局」；S 時 members 首讀 A.lastSeenAt=S−30s、B.lastSeenAt=S−4s，第 2 手輪 B
- **輸入**：leave(r,AHash,21,該離房請求摘要,Clock@S)
- **觀測通道**：回傳／拒絕；操作結束立即、在其它寫入前，Store.savedGame(r)、moves(g)、members(r) 首讀
- **預期輸出**：操作拒絕且無新棋步或席位效果；首讀 savedGame 已保存 timeout 且勝者 B
- **必須不變**：棋局識別、既有棋步與手數同輸入前；兩席繼續有效，A、B 最後在線同輸入前
- **預期 Red**：A 離席或首讀沒有 timeout
- **需求依據**：FR-008 FR-010 FR-016 US2-4

#### C57D 在線獲勝的 B 離開被改判認輸

- **類型**：TDD Slice
- **介面／seam**：D1～D3 Store.leave
- **意圖**：防止在線獲勝的 B 離開被改判認輸。
- **前置條件**：Fixture「Store 一手局」；S 時 members 首讀 A.lastSeenAt=S−30s、B.lastSeenAt=S−4s，第 2 手輪 B
- **輸入**：leave(r,BHash,21,該離房請求摘要,Clock@S)
- **觀測通道**：回傳／拒絕；操作結束立即、在其它寫入前，Store.savedGame(r)、moves(g)、members(r) 首讀
- **預期輸出**：B 的原會員離房成功，首讀 members 只剩 A；首讀 savedGame 已保存 timeout 且勝者 B
- **必須不變**：棋局識別、既有棋步與手數同輸入前；A 原座位及最後在線
- **預期 Red**：首讀改為 resignation 或勝方變成 A
- **需求依據**：FR-008 FR-010 FR-016 US2-4

#### C58D 等待對手返回時已逾期者離席

- **類型**：TDD Slice
- **介面／seam**：D1～D3 Store.leave
- **意圖**：防止等待對手返回時已逾期者離席。
- **前置條件**：Fixture「Store 一手局」；S 時 members 首讀 A.lastSeenAt=S−30s、B.lastSeenAt=S−10s，第 2 手輪 B
- **輸入**：leave(r,AHash,21,該離房請求摘要,Clock@S)
- **觀測通道**：回傳／拒絕；操作結束立即、在其它寫入前，Store.savedGame(r)、moves(g)、members(r) 首讀
- **預期輸出**：操作拒絕且無新棋步或席位效果；首讀 savedGame 結果仍 in_progress、winner=null；等待以無裁定及席位時間觀測，若返回提供狀態則為 paused
- **必須不變**：棋局識別、既有棋步與手數同輸入前；兩席繼續有效，A、B 最後在線同輸入前
- **預期 Red**：首讀 A 不在有效席或棋局有勝者
- **需求依據**：FR-008 FR-010 FR-016 US2-4

#### C59D 具資格的暫離席離開未依暫停局判認輸

- **類型**：TDD Slice
- **介面／seam**：D1～D3 Store.leave
- **意圖**：防止具資格的暫離席離開未依暫停局判認輸。
- **前置條件**：Fixture「Store 一手局」；S 時 members 首讀 A.lastSeenAt=S−30s、B.lastSeenAt=S−10s，第 2 手輪 B
- **輸入**：leave(r,BHash,21,該離房請求摘要,Clock@S)
- **觀測通道**：回傳／拒絕；操作結束立即、在其它寫入前，Store.savedGame(r)、moves(g)、members(r) 首讀
- **預期輸出**：B 原會員離房成功；首次 members 只剩 A，savedGame 為 resignation、勝者 A
- **必須不變**：棋局識別、既有棋步與手數同輸入前；A 原座位及最後在線
- **預期 Red**：保存 timeout 或 B 仍有效
- **需求依據**：FR-008 FR-010 US2-4

#### C60D 雙方到期時離席沒有保存作廢

- **類型**：TDD Slice
- **介面／seam**：D1～D3 Store.leave
- **意圖**：防止雙方到期時離席沒有保存作廢。
- **前置條件**：Fixture「Store 一手局」；S 時 members 首讀 A.lastSeenAt=S−30s、B.lastSeenAt=S−30s，第 2 手輪 B
- **輸入**：leave(r,AHash,21,該離房請求摘要,Clock@S)；重置後以 B 原身分重跑同一請求
- **觀測通道**：回傳／拒絕；操作結束立即、在其它寫入前，Store.savedGame(r)、moves(g)、members(r) 首讀
- **預期輸出**：操作拒絕且無新棋步或席位效果；首讀 savedGame 已保存 void 且無勝者
- **必須不變**：棋局識別、既有棋步與手數同輸入前；兩席繼續有效，A、B 最後在線同輸入前
- **預期 Red**：任一席真的離席或首讀仍 in_progress
- **需求依據**：FR-008 FR-010 FR-016 US2-4

#### C51a 在線對手未獲逾時勝

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3 Store.assessRooms
- **意圖**：防止在線對手未獲逾時勝。
- **前置條件**：Fixture「Store 一手局」；S 時 members 首讀 A.lastSeenAt=S−30s、B.lastSeenAt=S−4s，第 2 手輪 B；無 HTTP、無排程、無玩家呼叫
- **輸入**：assessRooms(Clock@S)
- **觀測通道**：回傳／拒絕；操作結束立即、在其它寫入前，Store.savedGame(r)、moves(g)、members(r) 首讀
- **預期輸出**：首讀 savedGame 已保存 timeout 且勝者 B
- **必須不變**：棋局識別、既有棋步與手數同輸入前；兩席繼續有效，A、B 最後在線同輸入前
- **預期 Red**：首讀 仍 in_progress
- **需求依據**：FR-010 US2-4

#### C51b 對手仍可返回時提早裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3 Store.assessRooms
- **意圖**：防止對手仍可返回時提早裁定。
- **前置條件**：Fixture「Store 一手局」；S 時 members 首讀 A.lastSeenAt=S−30s、B.lastSeenAt=S−10s，第 2 手輪 B；無 HTTP、無排程、無玩家呼叫
- **輸入**：assessRooms(Clock@S)
- **觀測通道**：回傳／拒絕；操作結束立即、在其它寫入前，Store.savedGame(r)、moves(g)、members(r) 首讀
- **預期輸出**：首讀 savedGame 結果仍 in_progress、winner=null
- **必須不變**：棋局識別、既有棋步與手數同輸入前；兩席繼續有效，A、B 最後在線同輸入前
- **預期 Red**：首讀 已有裁定
- **需求依據**：FR-010 US2-4

#### C51c 雙方到期但未作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3 Store.assessRooms
- **意圖**：防止雙方到期但未作廢。
- **前置條件**：Fixture「Store 一手局」；S 時 members 首讀 A.lastSeenAt=S−30s、B.lastSeenAt=S−30s，第 2 手輪 B；無 HTTP、無排程、無玩家呼叫
- **輸入**：assessRooms(Clock@S)
- **觀測通道**：回傳／拒絕；操作結束立即、在其它寫入前，Store.savedGame(r)、moves(g)、members(r) 首讀
- **預期輸出**：首讀 savedGame 已保存 void 且無勝者
- **必須不變**：棋局識別、既有棋步與手數同輸入前；兩席繼續有效，A、B 最後在線同輸入前
- **預期 Red**：首讀 仍 in_progress
- **需求依據**：FR-010 US2-4

#### C77a 連線入口失敗後原請求不能安全重試

- **類型**：TDD Slice
- **介面／seam**：D1～D3、B3 Store(Connections) 及下列公開方法
- **意圖**：防止連線入口失敗後原請求不能安全重試。
- **前置條件**：環境「Store 隔離、資料庫、時間」；每組設定首次執行時連線入口不可用；以獨立可用連線作唯讀
- **輸入**：各組以同一輸入先遇一次連線失敗，唯讀後恢復連線供應，重試一次。

  | 操作 | 各自重置的前提 | 公開輸入 | 失敗後立即唯讀 | 供應恢復後同輸入成功 |
  | --- | --- | --- | --- | --- |
  | registerRoom | 庫內僅原獨立房 r；r2 為測試提供未使用 UUID | registerRoom(r2, NEWROOM2, C, 小美, CHash, 41, 建房摘要, S) | members(r2) 空；原房不變 | r2 建成一席小美；重送取得同原收據 |
  | joinRoom | Fixture「Store 單席等候房」 | joinRoom(房碼, B, 小華, BHash, 42, 入房摘要, S) | members(r) 只保留原一席 | 同房增加小華一席；重送取得同原會員 |
  | ready | 環境「Store 隔離」；按 Fixtures 的公開建立方式建立一席已準備房並以 members 首次驗證 | ready(r,BHash,43,準備摘要,S,固定 B 先手來源) | 只 A 準備且沒有棋局 | 兩席準備、唯一空盤且 B 先手，重送同收據 |
  | play | Fixture「Store 一手局」；B 為當前席、兩席在線 | play(r,BHash,44,棋步摘要,g,2,2,S) | 僅原第 1 手與原回合 | 新增一手至第 2 欄底，原樣重送保留同一收據 |
  | leave | Fixture「Store 一手局」；雙席在線 | leave(r,AHash,45,離房摘要,Clock@S) | A 仍在席且無終局 | A 離席且 B 獲認輸勝；重送保留原收據 |
  | sync | Fixture「Store 一手局」；A.lastSeenAt=S−29.999s、B.lastSeenAt=S−4s | sync(r,AHash,Clock@S) | A 未續期、仍一手且無終局 | A 以原席返回且 lastSeenAt=S，恢復對局 |
  | assessRooms | Fixture「Store 一手局」；A.lastSeenAt=S−30s、B.lastSeenAt=S−4s | assessRooms(Clock@S) | 仍為原在局棋步且無裁定 | 逾時勝方 B；再評估不變 |
- **觀測通道**：錯誤回傳；獨立可用連線的公開 members、savedGame、moves 首讀及重試後的同一觀測
- **預期輸出**：故障嘗試得到資料存取錯誤；每組首讀與成功重試按輸入表，命令收據可重送者以同一操作鍵比對
- **必須不變**：故障後原有外部可讀狀態保持各組表列；重試後只保留一個該操作效果
- **預期 Red**：故障後已見新棋步、席位或裁定，或恢復連線後被舊收據阻擋無法正常提交
- **需求依據**：FR-015 FR-016；plan B3、data D1～D3、research §3

#### C77b 交易中途失敗留下半套資料

- **類型**：TDD Slice
- **介面／seam**：D1～D3、B3 同 C77a；中途故障控制待證
- **意圖**：防止交易中途失敗留下半套資料。
- **前置條件**：環境「Store 隔離、資料庫、時間」；各組同 C77a 區塊所列獨立初始資料；需能確定已有部分寫入且尚未提交
- **輸入**：各組使用 C77a 所列的原輸入，於已有部分寫入後、提交前造成資料存取錯誤；獨立首讀完成後才重試
- **觀測通道**：錯誤回傳；members、savedGame、moves 首讀；重試收據或公開回傳
- **預期輸出**：待可控制中斷時，失敗首讀同 C77a 各組未提交的原狀；重試一次得到 C77a 各組成功結果
- **必須不變**：各組已承諾席位、棋步、裁定、時間維持；失敗無占用同操作鍵
- **預期 Red**：例：play 拒絕但首讀已多一手，或 assessRooms 已改勝方
- **需求依據**：FR-015 FR-016；plan B3、data D1～D3、research §3

#### C79D 舊成功棋步重送漏存逾時與更換收據

- **類型**：TDD Slice
- **介面／seam**：D1～D3 Store.play
- **意圖**：防止舊成功棋步重送漏存逾時或更換收據。
- **前置條件**：Fixture「Store 一手局」；本組 A 為先手且已在第 1 欄成功落子，S 時 A 到期、B 在線；保留原第 1 手收據
- **輸入**：A 重送 play(r,AHash,6,原棋步摘要,g,1,1,S)
- **觀測通道**：回傳／拒絕；操作結束立即、在其它寫入前，Store.savedGame(r)、moves(g)、members(r) 首讀
- **預期輸出**：原操作收據（Store 可讀欄位）；首讀 savedGame 已保存 timeout 且勝者 B
- **必須不變**：棋局識別、既有棋步與手數同輸入前；兩席繼續有效，A、B 最後在線同輸入前
- **預期 Red**：取得原收據但棋局仍 in_progress，或原成功收據被拒絕替代
- **需求依據**：FR-010 FR-016

#### C80 定時裁定提交後同庫重啟裁定消失

- **類型**：TDD Slice
- **介面／seam**：B3 定時評估；D2 savedGame、members；HTTP POST /api/online/rooms/r/sync
- **意圖**：防止定時裁定提交後同庫重啟裁定消失。
- **前置條件**：Fixture「Store 一手局」；S 時 members 首讀 A.lastSeenAt=S−30s、B.lastSeenAt=S−4s，第 2 手輪 B；不啟動服務，執行 assessRooms(Clock@S)，首讀已保存 B timeout 勝
- **輸入**：結束執行 assessRooms 的獨立後端程序，保留同一 MySQL 容器及業務時間 S；新程序建立 Store 先唯讀，再啟動 HTTP 並由 A 原 Bearer 同步
- **觀測通道**：重啟 HTTP 前 savedGame／moves／members 首讀；服務啟動後的同步回應
- **預期輸出**：啟動前讀得原 g、原棋步及 timeout 勝者 B；啟動後 200 finished、B 勝且盤面相同
- **必須不變**：重啟前後同一棋局識別、棋步、兩席及兩席最後在線，原 timeout 裁定不改寫
- **預期 Red**：重啟前首讀裁定曾保存，重啟時的首讀卻為 in_progress
- **需求依據**：FR-010 FR-015

#### C46H A 已到期而 B 在線時同步未保存逾時勝方

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/r/sync
- **意圖**：防止A 已到期而 B 在線時同步未保存逾時勝方。
- **前置條件**：Fixture「HTTP 一手局」；S 時 members 首讀 A.lastSeenAt=S−30s、B.lastSeenAt=S−4s，第 2 手輪 B
- **輸入**：A 原 Bearer，無 body
- **觀測通道**：HTTP 回應；收到後立即 Store.savedGame(r)、moves(g)、members(r) 首讀，期間無其他客戶端操作；排程可能已介入
- **預期輸出**：200，status=finished、game.result=timeout、winnerMemberId=B、canAct=false；首讀 savedGame 已保存 timeout 且勝者 B
- **必須不變**：棋局識別、既有棋步與手數同輸入前；兩席繼續有效，A、B 最後在線同輸入前
- **預期 Red**：首讀仍是 in_progress
- **需求依據**：FR-010 US2-4

#### C47H A 到期而 B 暫離時同步提前裁定

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/r/sync
- **意圖**：防止A 到期而 B 暫離時同步提前裁定。
- **前置條件**：Fixture「HTTP 一手局」；S 時 members 首讀 A.lastSeenAt=S−30s、B.lastSeenAt=S−10s，第 2 手輪 B
- **輸入**：A 原 Bearer，無 body
- **觀測通道**：HTTP 回應；收到後立即 Store.savedGame(r)、moves(g)、members(r) 首讀，期間無其他客戶端操作；排程可能已介入
- **預期輸出**：200，status=paused、canAct=false、game.result=in_progress、winnerMemberId=null；首讀 savedGame 結果仍 in_progress、winner=null
- **必須不變**：棋局識別、既有棋步與手數同輸入前；兩席繼續有效，A、B 最後在線同輸入前
- **預期 Red**：替 B 提前判勝或更新 A 時間
- **需求依據**：FR-010 US2-4

#### C48H 資格尚存的 B 回來時未確定勝方

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/r/sync
- **意圖**：防止資格尚存的 B 回來時未確定勝方。
- **前置條件**：Fixture「HTTP 一手局」；S 時 members 首讀 A.lastSeenAt=S−31s、B.lastSeenAt=S−10s，第 2 手輪 B；於 S−1s 送 A 同步確認 paused 及未裁定，S 時 B 仍未到期
- **輸入**：B 原 Bearer，無 body
- **觀測通道**：HTTP 回應；收到後立即 Store.savedGame(r)、moves(g)、members(r) 首讀，期間無其他客戶端操作；排程可能已介入
- **預期輸出**：200，status=finished、game.result=timeout、winnerMemberId=B；首讀 savedGame 已保存 timeout 且勝者 B；首讀 B.lastSeenAt=S
- **必須不變**：棋局識別、既有棋步與手數同輸入前；A 的時間與原座位
- **預期 Red**：回來後仍停在 paused
- **需求依據**：FR-010 US2-4

#### C49H 兩席到期後同步未作廢

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/r/sync
- **意圖**：防止兩席到期後同步未作廢。
- **前置條件**：Fixture「HTTP 一手局」；S 時 members 首讀 A.lastSeenAt=S−30s、B.lastSeenAt=S−30s，第 2 手輪 B；先後組令 A=S−31s、B=S−30s，於 S−1s 以 A 同步讀到 paused，且在 S 前 B 不返回
- **輸入**：A 原 Bearer，無 body
- **觀測通道**：HTTP 回應；收到後立即 Store.savedGame(r)、moves(g)、members(r) 首讀，期間無其他客戶端操作；排程可能已介入
- **預期輸出**：200，status=finished、game.result=void、winnerMemberId=null、canAct=false；首讀 savedGame 已保存 void 且無勝者
- **必須不變**：棋局識別、既有棋步與手數同輸入前；兩席繼續有效，A、B 最後在線同輸入前
- **預期 Red**：仍等待或保存任一席勝利
- **需求依據**：FR-010 US2-4

#### C50H 裁定後原席同步改寫終局與期限

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/r/sync
- **意圖**：防止裁定後原席同步改寫終局或期限。
- **前置條件**：Fixture「HTTP 一手局」；S 時 members 首讀 A.lastSeenAt=S−30s、B.lastSeenAt=S−4s，第 2 手輪 B；同一 S 先由 A 同步，首讀確立 timeout、勝者 B，再採本案讀回
- **輸入**：A 原 Bearer，無 body
- **觀測通道**：HTTP 回應；收到後立即 Store.savedGame(r)、moves(g)、members(r) 首讀，期間無其他客戶端操作；排程可能已介入
- **預期輸出**：200，status=finished、game.result=timeout、winnerMemberId=B、canAct=false；首讀 savedGame 已保存 timeout 且勝者 B
- **必須不變**：棋局識別、既有棋步與手數同輸入前；兩席繼續有效，A、B 最後在線同輸入前；終局與勝方和同步前相同
- **預期 Red**：A.lastSeenAt 更新或勝方變更
- **需求依據**：FR-010 FR-015 US2-4

#### C52H 已到期的當前席可落子與漏存裁定

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/r/moves
- **意圖**：防止已到期的當前席可落子或漏存裁定。
- **前置條件**：Fixture「HTTP 一手局」；S 時 members 首讀 A.lastSeenAt=S−30s、B.lastSeenAt=S−4s，第 2 手輪 A
- **輸入**：A 原 Bearer，{operationId:21, gameId:g, turnNumber:2, columnNumber:2}
- **觀測通道**：HTTP 回應；收到後立即 Store.savedGame(r)、moves(g)、members(r) 首讀，期間無其他客戶端操作；排程可能已介入
- **預期輸出**：403，code=RECONNECT_EXPIRED；首讀 savedGame 已保存 timeout 且勝者 B
- **必須不變**：棋局識別、既有棋步與手數同輸入前；兩席繼續有效，A、B 最後在線同輸入前
- **預期 Red**：回應拒絕但首讀仍是 in_progress
- **需求依據**：FR-005 FR-010 FR-016 US2-4

#### C53H 仍在線的當前席在逾時終局落子

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/r/moves
- **意圖**：防止仍在線的當前席在逾時終局落子。
- **前置條件**：Fixture「HTTP 一手局」；S 時 members 首讀 A.lastSeenAt=S−30s、B.lastSeenAt=S−4s，第 2 手輪 B
- **輸入**：B 原 Bearer，{operationId:21, gameId:g, turnNumber:2, columnNumber:2}
- **觀測通道**：HTTP 回應；收到後立即 Store.savedGame(r)、moves(g)、members(r) 首讀，期間無其他客戶端操作；排程可能已介入
- **預期輸出**：409，code=GAME_FINISHED；首讀 savedGame 已保存 timeout 且勝者 B
- **必須不變**：棋局識別、既有棋步與手數同輸入前；兩席繼續有效，A、B 最後在線同輸入前
- **預期 Red**：保存棋步或首讀無逾時終局
- **需求依據**：FR-005 FR-010 US2-4

#### C54aH 待決時已到期的當前席可落子

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/r/moves
- **意圖**：防止待決時已到期的當前席可落子。
- **前置條件**：Fixture「HTTP 一手局」；S 時 members 首讀 A.lastSeenAt=S−30s、B.lastSeenAt=S−10s，第 2 手輪 A
- **輸入**：A 原 Bearer，{operationId:21, gameId:g, turnNumber:2, columnNumber:2}
- **觀測通道**：HTTP 回應；收到後立即 Store.savedGame(r)、moves(g)、members(r) 首讀，期間無其他客戶端操作；排程可能已介入
- **預期輸出**：403，code=RECONNECT_EXPIRED；首讀 savedGame 結果仍 in_progress、winner=null
- **必須不變**：棋局識別、既有棋步與手數同輸入前；兩席繼續有效，A、B 最後在線同輸入前
- **預期 Red**：A 取得成功棋步或裁定已確定
- **需求依據**：FR-005 FR-010 FR-016 US2-4

#### C54bH 待決時仍具資格的暫離席可落子

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/r/moves
- **意圖**：防止待決時仍具資格的暫離席可落子。
- **前置條件**：Fixture「HTTP 一手局」；S 時 members 首讀 A.lastSeenAt=S−30s、B.lastSeenAt=S−10s，第 2 手輪 B
- **輸入**：B 原 Bearer，{operationId:21, gameId:g, turnNumber:2, columnNumber:2}
- **觀測通道**：HTTP 回應；收到後立即 Store.savedGame(r)、moves(g)、members(r) 首讀，期間無其他客戶端操作；排程可能已介入
- **預期輸出**：409，code=GAME_PAUSED；首讀 savedGame 結果仍 in_progress、winner=null
- **必須不變**：棋局識別、既有棋步與手數同輸入前；兩席繼續有效，A、B 最後在線同輸入前
- **預期 Red**：落子被確認或 B 被當成已返回
- **需求依據**：FR-005 FR-009 FR-010 US2-4

#### C55H 雙方到期的落子未先保存作廢

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/r/moves
- **意圖**：防止雙方到期的落子未先保存作廢。
- **前置條件**：Fixture「HTTP 一手局」；S 時 members 首讀 A.lastSeenAt=S−30s、B.lastSeenAt=S−30s，第 2 手輪 B
- **輸入**：B 原 Bearer，{operationId:21, gameId:g, turnNumber:2, columnNumber:2}
- **觀測通道**：HTTP 回應；收到後立即 Store.savedGame(r)、moves(g)、members(r) 首讀，期間無其他客戶端操作；排程可能已介入
- **預期輸出**：403，code=RECONNECT_EXPIRED；首讀 savedGame 已保存 void 且無勝者
- **必須不變**：棋局識別、既有棋步與手數同輸入前；兩席繼續有效，A、B 最後在線同輸入前
- **預期 Red**：拒絕後首讀仍 in_progress
- **需求依據**：FR-005 FR-010 US2-4

#### C56H 已到期 A 的離開釋位與漏存裁定

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/r/leave
- **意圖**：防止已到期 A 的離開釋位或漏存裁定。
- **前置條件**：Fixture「HTTP 一手局」；S 時 members 首讀 A.lastSeenAt=S−30s、B.lastSeenAt=S−4s，第 2 手輪 B
- **輸入**：A 原 Bearer，{operationId:21}
- **觀測通道**：HTTP 回應；收到後立即 Store.savedGame(r)、moves(g)、members(r) 首讀，期間無其他客戶端操作；排程可能已介入
- **預期輸出**：403，code=RECONNECT_EXPIRED；首讀 savedGame 已保存 timeout 且勝者 B
- **必須不變**：棋局識別、既有棋步與手數同輸入前；兩席繼續有效，A、B 最後在線同輸入前
- **預期 Red**：A 離席或首讀沒有 timeout
- **需求依據**：FR-008 FR-010 FR-016 US2-4

#### C57H 在線獲勝的 B 離開被改判認輸

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/r/leave
- **意圖**：防止在線獲勝的 B 離開被改判認輸。
- **前置條件**：Fixture「HTTP 一手局」；S 時 members 首讀 A.lastSeenAt=S−30s、B.lastSeenAt=S−4s，第 2 手輪 B
- **輸入**：B 原 Bearer，{operationId:21}
- **觀測通道**：HTTP 回應；收到後立即 Store.savedGame(r)、moves(g)、members(r) 首讀，期間無其他客戶端操作；排程可能已介入
- **預期輸出**：200，離開收據屬 B；首讀有效席只有 A；首讀 savedGame 已保存 timeout 且勝者 B
- **必須不變**：棋局識別、既有棋步與手數同輸入前；A 原座位及最後在線
- **預期 Red**：首讀改為 resignation 或勝方變成 A
- **需求依據**：FR-008 FR-010 FR-016 US2-4

#### C58H 等待對手返回時已逾期者離席

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/r/leave
- **意圖**：防止等待對手返回時已逾期者離席。
- **前置條件**：Fixture「HTTP 一手局」；S 時 members 首讀 A.lastSeenAt=S−30s、B.lastSeenAt=S−10s，第 2 手輪 B
- **輸入**：A 原 Bearer，{operationId:21}
- **觀測通道**：HTTP 回應；收到後立即 Store.savedGame(r)、moves(g)、members(r) 首讀，期間無其他客戶端操作；排程可能已介入
- **預期輸出**：403，code=RECONNECT_EXPIRED；首讀 savedGame 結果仍 in_progress、winner=null
- **必須不變**：棋局識別、既有棋步與手數同輸入前；兩席繼續有效，A、B 最後在線同輸入前
- **預期 Red**：首讀 A 不在有效席或棋局有勝者
- **需求依據**：FR-008 FR-010 FR-016 US2-4

#### C59H 具資格的暫離席離開未依暫停局判認輸

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/r/leave
- **意圖**：防止具資格的暫離席離開未依暫停局判認輸。
- **前置條件**：Fixture「HTTP 一手局」；S 時 members 首讀 A.lastSeenAt=S−30s、B.lastSeenAt=S−10s，第 2 手輪 B
- **輸入**：B 原 Bearer，{operationId:21}
- **觀測通道**：HTTP 回應；收到後立即 Store.savedGame(r)、moves(g)、members(r) 首讀，期間無其他客戶端操作；排程可能已介入
- **預期輸出**：200，離開收據屬 B；首讀 savedGame 已保存 resignation、勝者 A；members 只剩 A；首讀 savedGame 已保存 resignation、勝者 A；members 只剩 A
- **必須不變**：棋局識別、既有棋步與手數同輸入前；A 原座位及最後在線
- **預期 Red**：保存 timeout 或 B 仍有效
- **需求依據**：FR-008 FR-010 US2-4

#### C60H 雙方到期時離席沒有保存作廢

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/r/leave
- **意圖**：防止雙方到期時離席沒有保存作廢。
- **前置條件**：Fixture「HTTP 一手局」；S 時 members 首讀 A.lastSeenAt=S−30s、B.lastSeenAt=S−30s，第 2 手輪 B
- **輸入**：A 原 Bearer，{operationId:21}；重置後以 B 原身分重跑同一請求
- **觀測通道**：HTTP 回應；收到後立即 Store.savedGame(r)、moves(g)、members(r) 首讀，期間無其他客戶端操作；排程可能已介入
- **預期輸出**：403，code=RECONNECT_EXPIRED；首讀 savedGame 已保存 void 且無勝者
- **必須不變**：棋局識別、既有棋步與手數同輸入前；兩席繼續有效，A、B 最後在線同輸入前
- **預期 Red**：任一席真的離席或首讀仍 in_progress
- **需求依據**：FR-008 FR-010 FR-016 US2-4

#### C36a 具資格離開未判對手勝

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/r/leave
- **意圖**：防止具資格離開未判對手勝。
- **前置條件**：Fixture「HTTP 一手局」；雙席均在線且未到期
- **輸入**：A {operationId:21}；首次唯讀之後，B 用原身分同步一次
- **觀測通道**：HTTP 回應；savedGame、moves、members 首讀；其後 B 快照
- **預期輸出**：離開 200；保存 resignation、勝者 B，有效席只剩 B；B 同步看到 finished 且無下一手
- **必須不變**：棋局識別、既有棋步與手數同輸入前；既有棋步第 1 手、欄 1，無新增棋步；B 原席位
- **預期 Red**：對手只看到暫停或未獲勝
- **需求依據**：FR-008 US2-1

#### C36b 具資格離開未判對手勝

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/r/leave
- **意圖**：防止具資格離開未判對手勝。
- **前置條件**：Fixture「HTTP 一手局」；S 時 members 首讀 A.lastSeenAt=S−10s、B.lastSeenAt=S−4s，第 2 手輪 B；先讓 B 在操作時點同步取得 paused，A 尚未到期
- **輸入**：A {operationId:21}；首次唯讀之後，B 用原身分同步一次
- **觀測通道**：HTTP 回應；savedGame、moves、members 首讀；其後 B 快照
- **預期輸出**：離開 200；保存 resignation、勝者 B，有效席只剩 B；B 同步看到 finished 且無下一手
- **必須不變**：棋局識別、既有棋步與手數同輸入前；既有棋步第 1 手、欄 1，無新增棋步；B 原席位
- **預期 Red**：對手只看到暫停或未獲勝
- **需求依據**：FR-008 US2-1

#### C37 已裁定房的正常離開更改終局

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/r/leave
- **意圖**：防止已裁定房的正常離開更改終局。
- **前置條件**：Fixture「HTTP 直四終局」；兩席仍有資格
- **輸入**：A {operationId:21}
- **觀測通道**：HTTP 回應；收到後立即 Store.savedGame(r)、moves(g)、members(r) 首讀，期間無其他客戶端操作；排程可能已介入
- **預期輸出**：200；首讀 A 已離席，保存 connect_four 且勝者等於原勝方
- **必須不變**：棋局識別、既有棋步與手數同輸入前；原裁定、勝者、B 原席位與在線時間
- **預期 Red**：A 離開使結果改成 resignation
- **需求依據**：FR-008 FR-016

#### C38 房外訪客離開更改房間

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/r/leave
- **意圖**：防止房外訪客離開更改房間。
- **前置條件**：Fixture「HTTP 一手局」
- **輸入**：C {operationId:21}
- **觀測通道**：HTTP 回應；隨即 Store.savedGame(r)、moves(g)、members(r) 唯讀
- **預期輸出**：403，code=ROOM_FORBIDDEN
- **必須不變**：有效席位、暱稱、準備狀態及各席最後在線同輸入前；棋步及裁定
- **預期 Red**：任一原席位消失
- **需求依據**：FR-016

#### C43b 未到期暫離者的合資格離開被視為返回

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/r/leave
- **意圖**：防止未到期暫離者的合資格離開被視為返回。
- **前置條件**：Fixture「HTTP 一手局」；S 時 members 首讀 A.lastSeenAt=S−10s、B.lastSeenAt=S−4s，第 2 手輪 B
- **輸入**：A 不做同步，送 {operationId:21}
- **觀測通道**：HTTP 回應；收到後立即 Store.savedGame(r)、moves(g)、members(r) 首讀，期間無其他客戶端操作；排程可能已介入
- **預期輸出**：200；A 離席，savedGame 確認 resignation、勝者 B
- **必須不變**：原棋步、B 席位及 B.lastSeenAt；離席後 A 的最後在線無唯讀出口
- **預期 Red**：棋局恢復進行或 A 離席後未判認輸
- **需求依據**：FR-008 FR-010 US2-1

#### C44 同庫重啟遺失最後的已確認棋步

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/r/sync；D1～D3 Store 唯讀
- **意圖**：防止同庫重啟遺失最後的已確認棋步。
- **前置條件**：Fixture「HTTP 一手局」；S=第 1 手之後 10s，讓 B 在 S−1s 同步；關閉服務並保留資料庫與原 Clock
- **輸入**：重啟服務，以 A 原 Bearer 對 r 同步，無 body
- **觀測通道**：啟動新 HTTP 前先讀 members、savedGame、moves；重啟後 A 同步快照
- **預期輸出**：首讀 r、A、B、g 和第 1 手欄 1 同原值；200 快照同原會員 id、g、盤、moveCount=1、turnNumber=2 及原當前席，status=playing
- **必須不變**：房間、會員 id 與原棋步
- **預期 Red**：首讀只有空盤或同步建立新會員
- **需求依據**：FR-011 FR-015 US2-3

#### C45 房碼與主動離席憑證取得原席快照

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/r/sync
- **意圖**：防止房碼或主動離席憑證取得原席快照。
- **前置條件**：Fixture「HTTP 一手局」；另一組用 Fixture「HTTP 已補位房」的已離席 B
- **輸入**：第一組 C 只知道 r 和房碼、用自己的 Bearer；另一組用 B 舊 Bearer；均對 r 同步、無 body
- **觀測通道**：HTTP 回應；收到後立即 Store.savedGame(r)、moves(g)、members(r) 首讀，期間無其他客戶端操作；排程可能已介入
- **預期輸出**：403，code=ROOM_FORBIDDEN；整份回應不含房間、棋盤或訊息
- **必須不變**：有效席位、暱稱、準備狀態及各席最後在線同輸入前；原棋局狀態
- **預期 Red**：回應含房內 members 或 messages
- **需求依據**：FR-011 FR-013 FR-016 US2-3

#### C23b 先提交的合法裁定被後續操作覆寫

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/r/moves；B3 POST /api/online/rooms/r/leave
- **意圖**：防止先提交的合法裁定被後續操作覆寫。
- **前置條件**：Fixture「HTTP 直四前一手」；雙席仍在線
- **輸入**：B 先完成落第 7 手、首次唯讀確認後 A 才離開；B {operationId:12, gameId:g, turnNumber:7, columnNumber:1}、A {operationId:21}。重疊資料組同時啟動二操作，只驗合法唯一結果集合
- **觀測通道**：各 HTTP 回應、各確認次序可安排時的首次 savedGame、moves、members；重疊組只讀最終一致結果
- **預期輸出**：先 200 且首讀 7 手 connect_four、B 勝；後 200、A 離席，仍保留原連四；重疊組末狀態恰屬其中一個合法結果，並與各回應相符
- **必須不變**：頭 6 手的落點、棋局 id 及 B 座位；已確認結果不得被覆寫
- **預期 Red**：末次讀回變成 resignation
- **需求依據**：FR-006 FR-008 FR-016

#### C23c 先提交的合法裁定被後續操作覆寫

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/r/moves；B3 POST /api/online/rooms/r/leave
- **意圖**：防止先提交的合法裁定被後續操作覆寫。
- **前置條件**：Fixture「HTTP 直四前一手」；雙席仍在線
- **輸入**：A 先完成離開、首次唯讀確認後 B 才落第 7 手；B {operationId:12, gameId:g, turnNumber:7, columnNumber:1}、A {operationId:21}。重疊資料組同時啟動二操作，只驗合法唯一結果集合
- **觀測通道**：各 HTTP 回應、各確認次序可安排時的首次 savedGame、moves、members；重疊組只讀最終一致結果
- **預期輸出**：先 200 且首讀 6 手 resignation、B 勝；後 409 GAME_FINISHED，仍為 6 手；重疊組末狀態恰屬其中一個合法結果，並與各回應相符
- **必須不變**：頭 6 手的落點、棋局 id 及 B 座位；已確認結果不得被覆寫
- **預期 Red**：第 7 手使首個已提交認輸消失
- **需求依據**：FR-006 FR-008 FR-016

#### C79H 舊成功棋步重送漏存逾時與更換收據

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/r/moves
- **意圖**：防止舊成功棋步重送漏存逾時或更換收據。
- **前置條件**：Fixture「HTTP 一手局」；本組 A 為先手且已在第 1 欄成功落子，S 時 A 到期、B 在線；保留原第 1 手收據
- **輸入**：A 以原 Bearer 重送 {operationId:6, gameId:g, turnNumber:1, columnNumber:1}
- **觀測通道**：HTTP 回應；收到後立即 Store.savedGame(r)、moves(g)、members(r) 首讀，期間無其他客戶端操作；排程可能已介入
- **預期輸出**：200 及原完整收據；首讀 savedGame 已保存 timeout 且勝者 B
- **必須不變**：棋局識別、既有棋步與手數同輸入前；兩席繼續有效，A、B 最後在線同輸入前
- **預期 Red**：取得原收據但棋局仍 in_progress，或原成功收據被拒絕替代
- **需求依據**：FR-010 FR-016

#### AJ-02 斷線、原頁重整續局與等待裁定

- **類型**：Acceptance Journey
- **介面／seam**：F3 等待重連與返房；F2 棋盤；B3 同步與離開
- **意圖**：保護斷線、原頁重整續局與等待裁定的完整使用者路徑。
- **前置條件**：環境「雙前景頁、時間」；各資料組用 AJ-01 步驟 1–4 建獨立空局，固定 A 先手
- **輸入**：

  1. A 點第 1 欄，兩頁確認第 1 手。
  2. 隔離 A 的連線且停止其同步；讓 B 的同步持續，推進至 A 最後在線後恰 5s；B 嘗試操作第 2 欄。
  3. 續局組在 A 最後在線後 29.999s 重整原 A 頁並恢復該頁連線；到期組保持 A 斷線，前進至 A 最後在線後恰 30s、B 在線。
  4. 續局組 B 點第 2 欄；到期組恢復 A 原頁連線並同步。

- **觀測通道**：各步之後的獨立前景頁面上可讀的面板、狀態及可操作控制。
- **預期輸出**：

  1. 兩頁第 1 欄底一顆 A 色，moveCount=1，輪 B。
  2. B 顯示「等待重連」，第 2 欄不可用且仍為原一手。
  3. 續局組恢復 A 原座位，兩頁同一手且輪 B；到期組 B 得到自己的逾時勝方提示並鎖盤。
  4. 續局組兩頁同盤兩手並輪 A；到期組 A 讀到同一逾時勝方，兩頁停用落子，仍只有原一手。

- **必須不變**：跨重整或裁定時均保留原房、A 原座位與第 1 手
- **預期 Red**：到期的 A 取回可操作棋盤，或及時返回取得空盤
- **需求依據**：FR-009 FR-010 FR-011 US2-2 US2-3 US2-4

### US3 在同一房間交換訊息

17 案，以以下出現次序開發。

#### C66 原席在可聊天狀態讀到錯誤訊息順序

- **類型**：TDD Slice
- **介面／seam**：B4 POST /api/online/rooms/r/messages、GET /api/online/rooms/r/messages
- **意圖**：防止原席在可聊天狀態讀到錯誤訊息順序。
- **前置條件**：Fixture「雙席 HTTP 等候房」、Fixture「HTTP 一手局」、Fixture「HTTP 直四終局」，三個獨立組且雙席正當
- **輸入**：A {operationId:51, messageText:" 先下這欄 " }；確認後 B {operationId:52, messageText:"知道了"}；兩席以原 Bearer 讀清單
- **觀測通道**：POST 回應；由有權席立即 GET /api/online/rooms/r/messages，另以 Store.members(r)、savedGame(r)、moves(g) 唯讀；兩個 POST 的收據
- **預期輸出**：兩筆均 200。兩席各讀到完全相同且依序只有 (1,A,小明,原文含兩端空格)、(2,B,小華,知道了)，收據各自指向同筆
- **必須不變**：棋局識別、棋步、盤面、手數、輪次及裁定同輸入前；等候組仍無棋局
- **預期 Red**：任一席看到洗掉空格的文字或相反次序
- **需求依據**：FR-012 US3-1

#### C61H 期限已到的 A 可發送與漏存逾時勝

- **類型**：TDD Slice
- **介面／seam**：B4 POST /api/online/rooms/r/messages、GET /api/online/rooms/r/messages；D2/D3 Store 唯讀
- **意圖**：防止期限已到的 A 可發送或漏存逾時勝。
- **前置條件**：Fixture「HTTP 一手局」；S 時 A.lastSeenAt=S−30s、B.lastSeenAt=S−4s
- **輸入**：A 原 Bearer {operationId:51, messageText:"落子囉"}
- **觀測通道**：POST 回應；由有權席立即 GET /api/online/rooms/r/messages，另以 Store.members(r)、savedGame(r)、moves(g) 唯讀；先取 savedGame、moves、members，不使用 sync；無其他客戶端寫入
- **預期輸出**：403，code=RECONNECT_EXPIRED；首次保存結果 timeout、勝者 B，訊息清單仍為空
- **必須不變**：棋局識別、既有棋步與手數同輸入前；雙方 lastSeenAt、原席與既有訊息內容
- **預期 Red**：回應 403 但棋局仍 in_progress，或讀到 A 新訊息
- **需求依據**：FR-010 FR-012 FR-016

#### C62H 在線勝方發訊時漏存逾時勝

- **類型**：TDD Slice
- **介面／seam**：B4 POST /api/online/rooms/r/messages、GET /api/online/rooms/r/messages；D2/D3 Store 唯讀
- **意圖**：防止在線勝方發訊時漏存逾時勝。
- **前置條件**：Fixture「HTTP 一手局」；S 時 A.lastSeenAt=S−30s、B.lastSeenAt=S−4s
- **輸入**：B 原 Bearer {operationId:51, messageText:"落子囉"}
- **觀測通道**：POST 回應；由有權席立即 GET /api/online/rooms/r/messages，另以 Store.members(r)、savedGame(r)、moves(g) 唯讀；先取 savedGame、moves、members，不使用 sync；無其他客戶端寫入
- **預期輸出**：200，收據含該訊息；首次保存結果 timeout、勝者 B，訊息清單恰好一筆，原文字為「落子囉」、senderMemberId=B、nickname=小華、sequenceNumber=1
- **必須不變**：棋局識別、既有棋步與手數同輸入前；雙方 lastSeenAt、原席與既有訊息內容
- **預期 Red**：讀到訊息但 savedGame 仍 in_progress
- **需求依據**：FR-010 FR-012 FR-016

#### C63H 已到期 A 在等待時仍可發訊

- **類型**：TDD Slice
- **介面／seam**：B4 POST /api/online/rooms/r/messages、GET /api/online/rooms/r/messages；D2/D3 Store 唯讀
- **意圖**：防止已到期 A 在等待時仍可發訊。
- **前置條件**：Fixture「HTTP 一手局」；S 時 A.lastSeenAt=S−30s、B.lastSeenAt=S−10s
- **輸入**：A 原 Bearer {operationId:51, messageText:"落子囉"}
- **觀測通道**：POST 回應；由有權席立即 GET /api/online/rooms/r/messages，另以 Store.members(r)、savedGame(r)、moves(g) 唯讀；先取 savedGame、moves、members，不使用 sync；無其他客戶端寫入
- **預期輸出**：403，code=RECONNECT_EXPIRED；首次保存結果 in_progress、無勝方，訊息清單仍為空；等待狀態保存缺公開唯讀，現有首讀只核對時間與尚未裁定。
- **必須不變**：棋局識別、既有棋步與手數同輸入前；雙方 lastSeenAt、原席與既有訊息內容
- **預期 Red**：收到拒絕但 GET 出現 A 訊息，或已提前裁定
- **需求依據**：FR-010 FR-012 FR-016

#### C64H 未到期暫離席發訊被視為返回

- **類型**：TDD Slice
- **介面／seam**：B4 POST /api/online/rooms/r/messages、GET /api/online/rooms/r/messages；D2/D3 Store 唯讀
- **意圖**：防止未到期暫離席發訊被視為返回。
- **前置條件**：Fixture「HTTP 一手局」；S 時 A.lastSeenAt=S−30s、B.lastSeenAt=S−10s；C43a 資料組 A=S−11s、B=S−10s，兩席均尚未到期
- **輸入**：B 原 Bearer {operationId:51, messageText:"落子囉"}
- **觀測通道**：POST 回應；由有權席立即 GET /api/online/rooms/r/messages，另以 Store.members(r)、savedGame(r)、moves(g) 唯讀；先取 savedGame、moves、members，不使用 sync；無其他客戶端寫入
- **預期輸出**：200，room.status=paused、收據含該訊息；首次保存結果 in_progress、無勝方，訊息清單恰好一筆，原文字為「落子囉」、senderMemberId=B、nickname=小華、sequenceNumber=1；兩組均保留 paused，B 原時間不動
- **必須不變**：棋局識別、既有棋步與手數同輸入前；雙方 lastSeenAt、原席與既有訊息內容
- **預期 Red**：B 的 lastSeenAt 被更新至 S，或暫停解除
- **需求依據**：FR-010 FR-012 FR-016

#### C65H 兩席到期仍能發訊與漏存作廢

- **類型**：TDD Slice
- **介面／seam**：B4 POST /api/online/rooms/r/messages、GET /api/online/rooms/r/messages；D2/D3 Store 唯讀
- **意圖**：防止兩席到期仍能發訊或漏存作廢。
- **前置條件**：Fixture「HTTP 一手局」；S 時 A.lastSeenAt=S−30s、B.lastSeenAt=S−30s
- **輸入**：A 原 Bearer {operationId:51, messageText:"落子囉"}
- **觀測通道**：POST 回應；由有權席立即 GET /api/online/rooms/r/messages，另以 Store.members(r)、savedGame(r)、moves(g) 唯讀；先取 savedGame、moves、members，不使用 sync；無其他客戶端寫入
- **預期輸出**：403，code=RECONNECT_EXPIRED；首次保存結果 void、無勝方，訊息清單仍為空
- **必須不變**：棋局識別、既有棋步與手數同輸入前；雙方 lastSeenAt、原席與既有訊息內容
- **預期 Red**：首讀仍 in_progress 或訊息新增
- **需求依據**：FR-010 FR-012 FR-016

#### C67 同庫重啟遺失房內訊息與棋步

- **類型**：TDD Slice
- **介面／seam**：B4 GET /api/online/rooms/r/messages；B3 POST /api/online/rooms/r/sync；D2 Store 唯讀
- **意圖**：防止同庫重啟遺失房內訊息或棋步。
- **前置條件**：Fixture「HTTP 兩則訊息局」；第 1 手後固定時間仍未到期，保留同庫
- **輸入**：停服，重啟前以新 Store 首讀；重開 HTTP，A 以原 Bearer 讀訊息和同步
- **觀測通道**：savedGame、moves、members 首讀；重啟後 GET、POST sync 回應
- **預期輸出**：A 占原席、原房與原 g；仍一手欄 1 底；兩則原文、原發訊者與原 sequenceNumber 完整同序
- **必須不變**：棋局識別、棋步、盤面、手數、輪次及裁定同輸入前；訊息清單及席位身分
- **預期 Red**：重啟後兩則訊息缺一或棋局回空盤
- **需求依據**：FR-015 FR-012 SC-004 US3-1

#### C68a 房外身分能讀房內訊息

- **類型**：TDD Slice
- **介面／seam**：B4 GET /api/online/rooms/r/messages
- **意圖**：防止房外身分能讀房內訊息。
- **前置條件**：Fixture「HTTP 一則訊息局」
- **輸入**：C 用自身 Bearer 讀 r，無 body
- **觀測通道**：POST 回應；由有權席立即 GET /api/online/rooms/r/messages，另以 Store.members(r)、savedGame(r)、moves(g) 唯讀
- **預期輸出**：403，code=ROOM_FORBIDDEN；整份房外回應無該房訊息、快照或憑證
- **必須不變**：棋局識別、棋步、盤面、手數、輪次及裁定同輸入前；有權者仍僅見原有一筆訊息
- **預期 Red**：回應含任何該房訊息
- **需求依據**：FR-013 FR-016 US3-2

#### C68b 房外身分能寫房內訊息

- **類型**：TDD Slice
- **介面／seam**：B4 POST /api/online/rooms/r/messages
- **意圖**：防止房外身分能寫房內訊息。
- **前置條件**：Fixture「HTTP 一則訊息局」
- **輸入**：C 用自身 Bearer {operationId:52, messageText:"房外文字"}
- **觀測通道**：POST 回應；由有權席立即 GET /api/online/rooms/r/messages，另以 Store.members(r)、savedGame(r)、moves(g) 唯讀
- **預期輸出**：403，code=ROOM_FORBIDDEN；整份房外回應無該房訊息、快照或憑證
- **必須不變**：棋局識別、棋步、盤面、手數、輪次及裁定同輸入前；有權者仍僅見原有一筆訊息
- **預期 Red**：有權席首讀出現房外文字
- **需求依據**：FR-013 FR-016 US3-2

#### C69 無效訊息內容被保存

- **類型**：TDD Slice
- **介面／seam**：B4 POST /api/online/rooms/r/messages、GET /api/online/rooms/r/messages
- **意圖**：防止無效訊息內容被保存。
- **前置條件**：Fixture「HTTP 一則訊息局」
- **輸入**：A {operationId:52, messageText:"  "} 及獨立資料組 {operationId:52, messageText:「好」重複 101 次}
- **觀測通道**：POST 回應；由有權席立即 GET /api/online/rooms/r/messages，另以 Store.members(r)、savedGame(r)、moves(g) 唯讀
- **預期輸出**：空白組 400 MESSAGE_BLANK；101 碼位組 400 MESSAGE_TOO_LONG；錯誤 message 可理解
- **必須不變**：唯一已存在訊息的完整內容與順序；棋局識別、棋步、盤面、手數、輪次及裁定同輸入前
- **預期 Red**：任一資料組新增訊息
- **需求依據**：FR-013 US3-2

#### C70 合法 Unicode 碼位長度被誤判

- **類型**：TDD Slice
- **介面／seam**：B4 POST /api/online/rooms/r/messages、GET /api/online/rooms/r/messages
- **意圖**：防止合法 Unicode 碼位長度被誤判。
- **前置條件**：Fixture「HTTP 一則訊息局」
- **輸入**：各組 A {operationId:52, messageText:「好」1 碼位、99 個「好」、99 個「好」後接「😀」共 100 碼位}
- **觀測通道**：POST 回應；由有權席立即 GET /api/online/rooms/r/messages，另以 Store.members(r)、savedGame(r)、moves(g) 唯讀
- **預期輸出**：每組 200；清單於原訊息後恰增加一筆，sequenceNumber=2，回讀字串逐碼位等於完整輸入
- **必須不變**：棋局識別、棋步、盤面、手數、輪次及裁定同輸入前；原訊息值及序號
- **預期 Red**：100 碼位組收到 MESSAGE_TOO_LONG 或補充平面字元被截斷
- **需求依據**：FR-013；合約 sendMessage

#### C72a 重送使同一訊息取得第二序號

- **類型**：TDD Slice
- **介面／seam**：B4 POST /api/online/rooms/r/messages、GET /api/online/rooms/r/messages
- **意圖**：防止重送使同一訊息取得第二序號。
- **前置條件**：Fixture「HTTP 一則訊息局」
- **輸入**：A {operationId:52, messageText:"再下一欄"}；兩份原封請求重疊提交
- **觀測通道**：POST 回應；由有權席立即 GET /api/online/rooms/r/messages，另以 Store.members(r)、savedGame(r)、moves(g) 唯讀；首次與重送的原始 HTTP 回應
- **預期輸出**：皆 200，整份收據相同；只有一筆新訊息「再下一欄」，sequenceNumber=2
- **必須不變**：棋局識別、棋步、盤面、手數、輪次及裁定同輸入前；原訊息序號 1 及內容
- **預期 Red**：清單新增兩筆同文或重送收據序號改為 3
- **需求依據**：FR-016

#### C72b 重送使同一訊息取得第二序號

- **類型**：TDD Slice
- **介面／seam**：B4 POST /api/online/rooms/r/messages、GET /api/online/rooms/r/messages
- **意圖**：防止重送使同一訊息取得第二序號。
- **前置條件**：Fixture「HTTP 一則訊息局」
- **輸入**：A {operationId:52, messageText:"再下一欄"}；第一次保存後丟棄交付給玩家的回應，原樣重送一次
- **觀測通道**：POST 回應；由有權席立即 GET /api/online/rooms/r/messages，另以 Store.members(r)、savedGame(r)、moves(g) 唯讀；首次與重送的原始 HTTP 回應
- **預期輸出**：皆 200，整份收據相同；只有一筆新訊息「再下一欄」，sequenceNumber=2
- **必須不變**：棋局識別、棋步、盤面、手數、輪次及裁定同輸入前；原訊息序號 1 及內容
- **預期 Red**：清單新增兩筆同文或重送收據序號改為 3
- **需求依據**：FR-016

#### C73 同房兩訊息重疊時排序不一致

- **類型**：TDD Slice
- **介面／seam**：B4 POST /api/online/rooms/r/messages、GET /api/online/rooms/r/messages
- **意圖**：防止同房兩訊息重疊時排序不一致。
- **前置條件**：Fixture「HTTP 一則訊息局」
- **輸入**：A {operationId:52, messageText:"我好了"} 與 B {operationId:53, messageText:"開始吧"} 各送一次且重疊；完成後兩席各讀清單
- **觀測通道**：POST 回應；由有權席立即 GET /api/online/rooms/r/messages，另以 Store.members(r)、savedGame(r)、moves(g) 唯讀；兩者 POST 收據及兩份 GET
- **預期輸出**：兩個 200，原序號 1 後各新增恰一筆，序號集合為 {2,3}。每個收據序號指同原文、發訊者；兩份清單按序號升序逐筆相同
- **必須不變**：棋局識別、棋步、盤面、手數、輪次及裁定同輸入前；序號 1 的原訊息
- **預期 Red**：兩筆拿到同一序號，或兩席次序不同
- **需求依據**：FR-012 FR-016

#### AJ-03 房內兩人交換訊息及重整後原序讀回

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3；B4、B3
- **意圖**：保護房內兩人交換訊息及重整後原序讀回的完整使用者路徑。
- **前置條件**：環境「雙前景頁」；以 AJ-01 步驟 1–5 建一手局，C 是第三個獨立頁，時間保持未到期
- **輸入**：

  1. A 輸入「落子囉」並傳送。
  2. B 看到第一則後輸入「知道了」並傳送。
  3. A 在期限內重整原頁。
  4. C 只持房碼，用房外身分造訪同房聊天情境。

- **觀測通道**：各步之後的獨立前景頁面上可讀的面板、狀態及可操作控制。
- **預期輸出**：

  1. 兩頁各看到一則「小明／落子囉」。
  2. 兩頁同序顯示「小明／落子囉」再「小華／知道了」。
  3. 重整頁回原席，兩頁同序顯示原暱稱與字串，保留一手原盤與回合。
  4. C 見「僅房內玩家可讀取或傳送訊息」，該房訊息數為 0；兩房內頁仍同序兩則。

- **必須不變**：原房、兩席、一手落點、手數與輪替在聊天室操作及重整後保持
- **預期 Red**：重整後排序反轉，或 C 頁取得任一房內訊息
- **需求依據**：FR-011 FR-012 FR-013 FR-015 SC-004 SC-005 US3-1 US3-2

#### C69F 無效訊息送出提示後草稿被清除

- **類型**：TDD Slice
- **介面／seam**：F4 聊天表單
- **意圖**：防止無效訊息送出提示後草稿被清除。
- **前置條件**：環境「雙前景頁」；以 AJ-03 步驟 1 建原訊息
- **輸入**：A 輸入兩個空格後傳送；另一組輸入 101 個「好」後傳送
- **觀測通道**：聊天輸入、提示與可見清單
- **預期輸出**：依序對應「請輸入訊息」、「訊息最多 100 字」，保留逐碼位相同的草稿
- **必須不變**：原清單及兩席棋盤與回合
- **預期 Red**：顯示提示後輸入框清空或清單新增無效訊息
- **需求依據**：FR-013 US3-2

#### C71 聊天將標記符號當作 HTML 結構渲染

- **類型**：TDD Slice
- **介面／seam**：F4 聊天清單
- **意圖**：防止聊天將標記符號當作 HTML 結構渲染。
- **前置條件**：環境「雙前景頁」；以 AJ-03 步驟 1 建原訊息
- **輸入**：A 輸入並傳送「<b>將軍</b>」，觀察 B 相應訊息的內容節點
- **觀測通道**：B 聊天清單的可見文字及訊息內容公開的 DOM 結構
- **預期輸出**：原樣顯示字串 <b>將軍</b>；在訊息內容中對應原文是文字節點，沒有由該字串產生的 b 元素
- **必須不變**：原訊息內容、盤面及回合
- **預期 Red**：B 只看到格式化的「將軍」，或訊息內容內出現 b 元素
- **需求依據**：FR-014 US3-3

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | --- | --- | --- | --- |
| NFR-001 | 雙本機前景頁，確認一手後對手 2 秒內看到該手與新回合 | TDD Slice | C32 | 單一可重現時間差即可斷言 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| --- | --- | --- |
| FR-001 | US1 | C01、C03、AJ-01 |
| FR-002 | US1 | C04、C06、C05 |
| FR-003 | US1 | C10、C11、C12a、C12b、AJ-01 |
| FR-004 | US1 | C14、C30、AJ-01、C31a、C31b |
| FR-005 | US1、US2 | C14、C15、C16、C17、C18、C19、C22、AJ-01、C39、C52D、C53D、C54aD、C54bD、C55D、C52H、C53H、C54aH、C54bH、C55H |
| FR-006 | US1、US2 | C25、C26、C27、C28、C29、C19、C23a、AJ-01、C23b、C23c |
| FR-007 | US1 | C33、C34、C05 |
| FR-008 | US2 | C56D、C57D、C58D、C59D、C60D、C56H、C57H、C58H、C59H、C60H、C36a、C36b、C37、C43b、C23b、C23c |
| FR-009 | US2 | C39、C40、C42、C54bD、C54bH、AJ-02 |
| FR-010 | US2、US3 | C39、C41、C42、C46D、C47D、C48D、C49D、C50D、C52D、C53D、C54aD、C54bD、C55D、C56D、C57D、C58D、C59D、C60D、C51a、C51b、C51c、C79D、C80、C46H、C47H、C48H、C49H、C50H、C52H、C53H、C54aH、C54bH、C55H、C56H、C57H、C58H、C59H、C60H、C43b、C79H、AJ-02、C61H、C62H、C63H、C64H、C65H |
| FR-011 | US1、US2、US3 | C09、C41、C44、C45、AJ-02、AJ-03 |
| FR-012 | US3 | C66、C61H、C62H、C63H、C64H、C65H、C67、C73、AJ-03 |
| FR-013 | US2、US3 | C45、C68a、C68b、C69、C70、AJ-03、C69F |
| FR-014 | US3 | C71 |
| FR-015 | US1、US2、US3 | C01、C50D、C77a、C77b、C80、C50H、C44、C67、AJ-03 |
| FR-016 | US1、US2、US3 | C02、C06、C07、C11、C12a、C13、C19、C20、C21a、C21b、C22、C23a、C35、C08a、C08b、C08c、C78、C52D、C54aD、C56D、C57D、C58D、C60D、C77a、C77b、C79D、C52H、C54aH、C56H、C57H、C58H、C60H、C37、C38、C45、C23b、C23c、C79H、C61H、C62H、C63H、C64H、C65H、C68a、C68b、C72a、C72b、C73 |
| FR-017 | US1 | C74、C75 |
| FR-018 | US1 | C76 |
| NFR-001 | US1 | C32 |
| SC-001 | US1 | AJ-01 |
| SC-002 | US1 | C32 |
| SC-003 | US1 | C21a |
| SC-004 | US3 | C67、AJ-03 |
| SC-005 | US3 | AJ-03 |
| US1-1 | US1 | C01、C03、AJ-01 |
| US1-2 | US1 | C04、C05 |
| US1-3 | US1 | C10、C11、C12a、C12b、AJ-01 |
| US1-4 | US1 | C14、C30、AJ-01、C31a、C31b、C32 |
| US1-5 | US1 | C15、C16、C17、C18、C19 |
| US1-6 | US1 | C25、C26、C27、C28、C29、AJ-01 |
| US1-7 | US1 | C33、C34 |
| US1-8 | US1 | C74、C75、C76 |
| US2-1 | US2 | C36a、C36b、C43b |
| US2-2 | US2 | C39、C40、AJ-02 |
| US2-3 | US2 | C41、C44、C45、AJ-02 |
| US2-4 | US2 | C46D、C47D、C48D、C49D、C50D、C52D、C53D、C54aD、C54bD、C55D、C56D、C57D、C58D、C59D、C60D、C51a、C51b、C51c、C46H、C47H、C48H、C49H、C50H、C52H、C53H、C54aH、C54bH、C55H、C56H、C57H、C58H、C59H、C60H、AJ-02 |
| US3-1 | US3 | C66、C67、AJ-03 |
| US3-2 | US3 | C68a、C68b、C69、AJ-03、C69F |
| US3-3 | US3 | C71 |

跨故事驗收 1 由 C44、C67、C80 及 AJ-03 合看恢復的席位、棋步、裁定與訊息排序。跨故事驗收 2 由 C06、C07、C11、C12a、C20、C21a／b、C23a–c、C35、C38、C68a／b、C72a／b、C78 驗證原身分、原操作與副作用。

FR-002、FR-007、FR-008、FR-016 與 SC-003 的顯式競爭、拒絕或提交斷言由 JVM 組觀測交易及首讀，Chromium 旅程沒有同一組重疊請求或首讀鑑別。FR-014、FR-017、FR-018、NFR-001 及 SC-002 由前端組斷言可見文字節點、模式與樣式或使用者實測時間，JVM 回應不能取代畫面。其餘需求依表中案例檢查相關層的公開效果。

## 風險與未涵蓋

- **HTTP 排程與命令歸因**。C46H–C60H、C61H–C65H、C79H、AJ-02 保留實際 HTTP 身分、輸入、回應及顯示。從時間到門檻至該命令回應或首次唯讀，`OnlinePresenceScheduler` 仍可能先寫；凍結 Clock 無法排除已排定的背景執行。合約 info 與 plan.md B3 要求回應前裁定，research.md §3 及參考 `OnlineTestEnvironment.startHttp()` 未證實可單獨停排程、提供提交先後或取得寫入者。對應 D 案和 C51a–c 用隔離 Store 核對該公開操作的效果。待證的 HTTP 接線仍須以 online context 的排程控制或可公開取證的提交順序驗證。
- **訊息只有 HTTP 寫入**。C61H、C62H、C65H 能比對回應、訊息及首讀已保存的勝負。無可確認的具名公開寫入方法能接受同一 Bearer 等效身分、執行同一發訊權限及保存交易，故發訊命令本身是否完成逾時寫入仍待前款控制。C63H、C64H 的未裁定及最後在線可唯讀。C64H 另從成功回應驗 paused，C63H 的拒絕回應無快照，沒有公開唯讀狀態能證明等待已保存。到期成員能否在雙到期後立即使用 GET messages 取證需以合約 listMessages 與實際接線核對；若出口拒絕，C65H 仍核對命令拒絕、棋局與原時間，該組的訊息保存效果待有權唯讀出口。
- **唯讀欄位限制**。C40、C42、C47D、C54aD／bD、C58D、C51b 的首讀直接證明原棋步、在線時間、是否裁定。Store 的拒絕及 assessRooms 無唯讀房間狀態欄，不能單憑首讀無裁定認定已保存 paused。C36b、C43b、C57D／H、C59D／H 的離席者不再出現在 members，不能在離席後讀其時間。C08、C77、C78 只能由公開成功／重送結果與首次房內狀態取證，無常規唯讀出口列出所有保留收據。來源為 research.md §3 公開讀取及摘錄。
- **故障時點**。C77a 是連線開啟失敗的重試保護。C77b 七個操作在部分寫入後的回滾仍待核實可控制故障點，需能從 Connections 入口的受控連線證明故障達到「已執行部分寫入，尚未提交」並由獨立正常連線觀測。宣告及 savedGame 讀取交易摘錄不足以證明各命令的回滾。C80 首讀須在 HTTP 開啟、同步或排程執行之前完成。
- **公開接線、輸入能力與並行**。參考目錄是摘錄，尚無可執行完整應用。C31a／b 等待 F2 公開快照入口；雙頁、HTTP 真實重送、重啟、Clock 與先手映射、AJ-03 的第三頁房外呈現，需要接線後驗證。C06、C07、C11、C21a、C22、C23b／c 重疊組、C72a、C73、C78 要證明請求重疊，並記錄第一個可歸因讀值；單靠同時發出請求無法確認交易排序。C23b／c 的確定序列只驗明列的先後，重疊組只驗合法結果集合。
- **合約細節**。HTTP 以 OpenAPI schema 為準，參考 Service 摘錄的 RoomSnapshot/Receipt 欄位不完全相同，接線需核對 `code`、`canAct`、`message` 等；不替 Store 指定拒絕型別與 HTTP 錯誤碼映射。C74／C75 只驗 FR-017 及 UI §4 明列的輪替、應手與控制，現有資料未提供電腦選欄的演算法與固定結果。輸入及畫面缺少逐字文案處只比對已定義的行為。
- **已選情境的共用去向**。C43a 是 C64H 的雙席均未到期資料組。C44 的原頁重整另由 AJ-02 驗證。C68 的房外同步共用 C45，標記文字的傳輸保真共用 C66 的同類文字保真斷言並由 C71 觀察實際標記輸入的兩頁渲染。NFR-001 只規定單次本機觀測門檻，計畫未加入抽樣百分比。
