# 四子棋線上雙人對戰測試規劃草稿

## 測試範疇

規劃依據為 [規格](project/specs/001-connect-four-online/spec.md)、[介面盤點](project/specs/001-connect-four-online/plan.md)、[研究](project/specs/001-connect-four-online/research.md)、[技術堆疊](project/specs/001-connect-four-online/techstack.md)、[OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml)、[資料模型](project/specs/001-connect-four-online/data/data-model.dbml)、[UI 規劃](project/specs/001-connect-four-online/ui/plan.md)、[參考限制](project/reference/constraints.md)及[固定選案](selected.md)。

不納入 spec 的 Out of Scope 所列對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管與歷史清單。原同機及人機模式驗證入口及規格明列操作。

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
| --- | --- | --- | --- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 建立原房、雙席、唯一開局及已確認棋步 |
| 2 | US2 離線後在期限內續局 | US1 | 用原席、已保存棋步和結果測試續局 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 訊息重整與期限案例沿用已確認棋局、原身分同步及權限 |

每個故事依資料層、後端、唯一驗收旅程及前端切片排列。案例保留原選案代號和去向。

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | UI O1、O5 與 §4–5 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | UI O2 與 §2、§4–5 | US1、US2 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | UI O3 與 §4–5 | US2 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | UI O4 與 §4–5 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | OpenAPI createRoom、joinRoom、markReady | US1、US2 | 後端與資料 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | OpenAPI playMove | US1、US2 | 後端與資料 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | OpenAPI syncRoom、leaveRoom | US1～US3 | 後端與資料 |
| B4 | 房內訊息 | 後端（前端 → 後端） | OpenAPI sendMessage、listMessages | US3 | 後端與資料 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | DBML d1_room_membership | US1～US3 | 後端與資料 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | DBML d2_game | US1～US3 | 後端與資料 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | DBML d3_presence | US2、US3 | 後端與資料 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | DBML d4_messages | US3 | 後端與資料 |

| 測試組 | 涵蓋介面 | 測試層級 | 命令 |
| --- | --- | --- | --- |
| 後端與資料 | B1–B4、D1–D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL；公開 Store 與 HTTP 整合 | `mvn -f connect-four/backend/pom.xml verify` |
| 瀏覽器 | F1–F4 | Playwright Chromium；畫面切片與真雙頁旅程 | `npm --prefix connect-four/frontend run test:e2e` |

## Seams

HTTP 根路徑是 `/api/online/rooms`。公開入口為待實作的能力。最早使用點依 Fixtures 及各入口首案。時間、建構與唯讀能力依 research §3–4 的參考宣告及查詢摘錄。

| 介面 | 公開入口 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| D1 | Store registerRoom、joinRoom、ready、leave 及唯讀 members | 同房准入、收據、搶位、準備清除及釋位 | Bearer 接線與 HTTP 映射 |
| D2 | Store ready、play、leave、assessRooms 及唯讀 savedGame、moves | 開局、棋步、收據與終局保存 | 畫面與已提交的房間 paused |
| D3 | Store sync、assessRooms、play、leave 及唯讀 members | UTC 微秒界線、原席續期、已存結果、保留在線時間 | 離開席的時間與正式排程歸因 |
| D4 | POST／GET /{roomId}/messages 加同庫重啟 | 真庫訊息順序、原文與重啟復原 | 獨立資料層的訊息寫入 |
| B1 | POST 根路徑、/join、/{roomId}/ready | 准入接線、授權及準備結果 | 畫面與單靠回應的交易歸因 |
| B2 | POST /{roomId}/moves | 重力、輪次、結果、錯誤及收據 | 畫面與背景是否先裁定 |
| B3 | POST /{roomId}/sync、/{roomId}/leave | 恢復原席、認輸、期限、重啟及實際權限 | 背景是否先裁定 |
| B4 | POST／GET /{roomId}/messages | 授權、原文、Unicode、排序、錯誤及重播 | POST 與排程何者裁定 |
| F1、F2 | UI O1、O2、O5 的模式、入房、準備、棋盤與各欄操作 | 進房、回合、版本、樣式與同步速度 | 資料交易寫入者 |
| F3、F4 | UI O3、O4 的離房、重整和聊天 | 等待續局、錯誤、畫面鎖定、文字節點 | 期限裁定的交易寫入者 |

各受干擾情境的選用、排除及原去向沿用[選案明細](selected.md#選案)。公開命令做目標業務操作，savedGame、moves、members 及 GET messages 可唯讀。sync 與 assessRooms 會另外更新可觀察狀態，目標為其他命令時不得用作首讀。直接 Store 保留業務身分、時序與交易；HTTP 案持續保護真實憑證、接線及錯誤映射。

## 測試資料與環境

### 環境

- **隔離**。每案及各獨立分支重新遷移空 MySQL 8.4 connect_four_test。重啟分支保留同庫、原憑證及時鐘，只重啟 HTTP。隔離 Store 案僅啟動容器及公開連線來源，從置備後至首讀沒有 HTTP、排程或其他寫入者。
- **時間**。t0 = 2026-12-13T00:00:00Z。建房、入房與開局於固定 t0 完成。以 UTC 微秒控制業務時鐘，只有指定席位於指定時刻同步以設定最後在線。單寫入者觀測期間不另做同步或評估。HTTP 停止非必要的用戶端輪詢，online 背景仍可能執行。若只說對手在線，使用 t0+29 秒同步以建立 t0+30 秒仍在線；5 秒門檻用 t0+4 秒，29.999999 秒門檻用 t0+29 秒。J01 使用本機測試埠 8194、5194、雙前景連線且無附加延遲。
- **身份與亂數**。小明、小華、小美各持高熵 Bearer，分頁獨立，重整保有原頁身分。Store 使用各憑證相對應的 tokenHash。若案例指定先手，由可控來源選取該原席。兩種抽籤結果分開重跑。未指定時由 firstMemberId 識別先手，不固定顏色。
- **首讀**。在更動前讀取擬比對的持久值，命令回傳後立即依該案通道唯讀。具棋局時，以 savedGame(roomId) 加 moves(gameId) 讀出局與有序棋步；需比對席位與在線時並讀 members(roomId)。GET messages 只由仍具會籍的原席讀取。因 members 只回有效席位，主動離房時核對該席消失及仍有效席位時間。
- **識別與輸入**。R、G、K 分別是回應取得的原 roomId、gameId、房碼；具名成員 ID 從各自回應取得。每個新操作用新 UUID，案例首次可用 00000000-0000-4000-8000-000000000001，之後依次用不同 UUID。重送沿用同一身分、操作識別、目標與輸入。Store 准入以新 UUID、房碼作輸入；依相同操作種類、目標和入參提供 requestHash，原樣重送時沿用。空白聊天用兩個 U+0020。

### Fixtures

| 名稱 | 建立方式 | 最早可用 |
| --- | --- | --- |
| 空庫與訪客 | 空庫，三訪客各獨立 Bearer；頁面從模式選單開始 | US1 C01 前（環境） |
| 單席房 | 以小明的身分和「小明」建房，記下回傳房、碼及席 | US1 C01（Store）、C05（HTTP）後 |
| 雙席等候房 | 小華用「小華」及單席房房碼加入，兩席都未準備 | US1 C02（Store）、C05（HTTP）後 |
| 雙席空盤 | 雙席等候房各用自己的憑證確認準備；以開局回應取得局 ID 及先手 | US1 C10（Store）、C12（HTTP）、J01（UI）後 |
| 一手盤 | 雙席空盤的指定先手落第 1 欄，底列第 1 格有一顆棋；另一座位輪到第 2 手 | US1 C16（Store）、C18（HTTP）、J01（UI）後 |
| 滿欄盤 | 雙席空盤，小明先手，兩人交替落第 3 欄六次 | US1 C18（HTTP）、J01（UI）後 |
| 六手盤、七手盤 | 小明先手依序落 1、2、1、2、1、2；七手盤再落 1，確定小明直連四 | US1 C18、C28（HTTP）、J01（UI）後 |
| 只有首則訊息 | 一手盤中小明送「先來」，以原席 GET 讀回原訊息及收據序號 1 | US3 C77（HTTP）、J03（UI）後 |

## 測試案例

### 比對方式

- 身分、房局 ID、UTC 微秒、錯誤代碼及原文精確相等。序列比長度、順序及逐項欄位，席位以原成員 ID 對照。收據逐欄比對，快照使用本次請求的當前狀態。無勝方為 null，無持久棋局是公開空回傳。
- 盤面為 6×7，由頂列往底列；落點列從底起算，等於該欄加入本手後的棋子數。依先手與奇偶手數重建顏色和回合。moveCount 等於已確認手數；終局不提供下一手與當前玩家。
- HTTP 成功為建房、加入 201，其餘指定成功命令或讀取 200。拒絕比對合約明列的狀態和 code；僅有語意時驗拒絕和保存結果。畫面依文案、文字節點、棋子格位和控制項可用性比對。並行以允許結果集合判斷；受控順序依已完成回應及首讀比對，不由同時起跑推定。

### US1

#### 資料庫 TDD Slice

#### C01 小明建房後以同一憑證、operationId 與輸入重送（D01）

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.registerRoom + OnlineRoomStore.members(roomId)
- **意圖**：防止重送另開一房。
- **前置條件**：Fixture「空庫與訪客」。空測試庫。
- **輸入**：registerRoom(R, K, 小明席位 UUID, "小明", 小明 tokenHash, ID, 摘要, t0) 原樣呼叫兩次。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.members(R)。
- **預期輸出**：只有小明一席，回傳同一房、席位和收據
- **必須不變**：無；開始時沒有已建立的房間或棋局。
- **預期 Red**：同一建房操作重送得到不同房或席 ID。
- **需求依據**：FR-001、FR-015、FR-016
- **斷言來源**：FR-001、FR-015、FR-016；DBML D1；research.md §3；research §3–4 公開 Store 與測試環境；[原選案](selected.md)。

#### C02 小華、小美以不同憑證和操作識別重疊加入（D01）

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.joinRoom + OnlineRoomStore.members(roomId)
- **意圖**：防止一個空位被兩筆准入同時取得。
- **前置條件**：Fixture「單席房」。小明的等候房只有一空席。
- **輸入**：小華、小美各以自己的成員 UUID、新 ID、tokenHash 及摘要，並行 joinRoom(K, 成員 UUID, 各自暱稱, tokenHash, ID, 摘要, t0)。重送勝方。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.members(R)。
- **預期輸出**：只新增一個有效席位；重送勝方請求仍回原席位
- **必須不變**：保留原房中未離開的原成員 ID 及分配席位；以回傳或有效成員唯讀值比對。
- **預期 Red**：重疊准入後多出第三個有效席。
- **需求依據**：FR-002、FR-016
- **斷言來源**：FR-002、FR-016；DBML D1；research.md §3；research §3–4 公開 Store 與測試環境；[原選案](selected.md)。

#### C10 依序只讓小明準備（D02）

- **類型**：TDD Slice
- **介面／seam**：D1、D2／OnlineRoomStore.ready + OnlineRoomStore.savedGame(roomId)
- **意圖**：防止雙席準備產生額外棋局。
- **前置條件**：Fixture「雙席等候房」。小明建房，小華已入房，尚未開局。
- **輸入**：兩種指定先手各一房。依序呼叫 ready(R, 原席 tokenHash, 各自 ID, 摘要, t0, 可控首手來源)。各次提交讀 savedGame，最後重送小華。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.members(R)。
- **預期輸出**：第一筆不開局；第二筆提交唯一空局，firstMemberId 是抽中的原玩家；重送維持局識別
- **必須不變**：保留原房中未離開的原成員 ID 及分配席位；以回傳或有效成員唯讀值比對。
- **預期 Red**：雙席準備重送得到第二個局 ID。
- **需求依據**：FR-003、FR-015、FR-016
- **斷言來源**：FR-003、FR-015、FR-016；DBML D1–D2；research.md §3–4；research §3–4 公開 Store 與測試環境；[原選案](selected.md)。

#### C14 小華離開（D03）

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.leave + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「雙席等候房」。小明建房，小華已入房，尚未開局，只有小明已準備。
- **輸入**：以小華原身分呼叫 leave(R, tokenHash, ID, 摘要, 固定在 t0 的 Clock)；另單席房由小明以其原身分執行。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.members(R)。
- **預期輸出**：小華席位釋出，小明仍在座且未準備；單席離開後無有效席位
- **必須不變**：保留原房中未離開的原成員 ID 及分配席位；以回傳或有效成員唯讀值比對。
- **預期 Red**：剩餘座位仍為 ready=true。
- **需求依據**：FR-007、FR-016
- **斷言來源**：FR-007、FR-016；DBML D1；research.md §3；research §3–4 公開 Store 與測試環境；[原選案](selected.md)。

#### C16 同憑證、同操作識別同時落第 1 欄兩次（D04）

- **類型**：TDD Slice
- **介面／seam**：D2／OnlineRoomStore.play + OnlineRoomStore.moves(gameId) + OnlineRoomStore.savedGame(roomId)
- **意圖**：防止原落子被套用兩次。
- **前置條件**：Fixture「雙席空盤」。雙席在線、空盤、小明輪到第 1 手。
- **輸入**：並行兩次 play(R, 小明 tokenHash, 同一 ID, 同一摘要, G, 1, 1, t0)。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：只有第 1 手第 1 欄；同棋步收據，輪次只推進一次
- **必須不變**：原局 ID 與先手；任何原已確認前綴棋步及原格位不變。
- **預期 Red**：兩次原操作回應使手數推進兩格。
- **需求依據**：FR-005、FR-015、FR-016、SC-003
- **斷言來源**：FR-005、FR-015、FR-016、SC-003；DBML D2；research.md §3；research §3–4 公開 Store 與測試環境；[原選案](selected.md)。

#### 後端 TDD Slice

#### C05 小明用暱稱建房（B01）

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms；POST /api/online/rooms/join
- **意圖**：防止准入重播更換原身分。
- **前置條件**：Fixture「空庫與訪客」。全新獨立憑證。
- **輸入**：小明建房 nickname=小明，小華加入 nickname=小華、code=K；各用原憑證、原 operationId 及原 body 重送。 依合約送各自 Bearer，create：operationId、nickname=小明；join：operationId、code=該房 K、nickname=具名訪客。
- **觀測通道**：命令回應／公開回傳。
- **預期輸出**：201，兩個不同座位屬於同一房，每個重送回原收據 成功狀態依比對方式；以原回應或公開讀值判定。
- **必須不變**：保留原房中未離開的原成員 ID 及分配席位；以回傳或有效成員唯讀值比對。
- **預期 Red**：同一成功操作重送取得不同原席或收據。
- **需求依據**：FR-001、FR-015、FR-016、US1-1
- **斷言來源**：FR-001、FR-015、FR-016、US1-1；OpenAPI createRoom／joinRoom；[原選案](selected.md)。

#### C06 小美分別用兩個房碼加入（B01）

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「雙席等候房」。存在一個雙人等候房，以及一個從未分配的合法形狀房碼。
- **輸入**：小美用不同新 ID 提交 nickname=小美，code 分別為雙席房 K 及空庫未分配的 Z9X8V7。 依合約送各自 Bearer，join：operationId、code=該房 K、nickname=具名訪客。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.members(R)。
- **預期輸出**：409 ROOM_FULL 及 404 ROOM_NOT_FOUND，原滿房仍兩席。
- **必須不變**：保留原房中未離開的原成員 ID 及分配席位；以回傳或有效成員唯讀值比對。
- **預期 Red**：滿房准入仍為 201。
- **需求依據**：FR-002、US1-2
- **斷言來源**：FR-002、US1-2；OpenAPI joinRoom；[原選案](selected.md)。

#### C07 送出兩個競爭請求（B01）

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「單席房」。最後一席尚空，小華與小美均未入房。
- **輸入**：小華、小美用各自的 nickname、Bearer、新 ID、同一 code=K 競逐；成功者原樣重送。 依合約送各自 Bearer，join：operationId、code=該房 K、nickname=具名訪客。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.members(R)。
- **預期輸出**：恰好一個准入成功，重送保留該席位 成功狀態依比對方式；以原回應或公開讀值判定。
- **必須不變**：保留原房中未離開的原成員 ID 及分配席位；以回傳或有效成員唯讀值比對。
- **預期 Red**：競逐同一空位的兩者皆回 201。
- **需求依據**：FR-002、FR-016
- **斷言來源**：FR-002、FR-016；OpenAPI joinRoom；[原選案](selected.md)。

#### C08 以同憑證、同 operationId 更改暱稱、改用加入動作或改目標房（B01）

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms；POST /api/online/rooms/join
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「單席房」。小明的建房操作已成功。
- **輸入**：以小明已確認的建房 ID 分別改 nickname 為「小明改」、改為 join(code=K,nickname=小明) 或改目標為另一房回應的房碼。每支從原收據狀態獨立執行。 依合約送各自 Bearer，create：operationId、nickname=小明；join：operationId、code=該房 K、nickname=具名訪客。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.members(R)。
- **預期輸出**：409 OPERATION_CONFLICT，原房、席及收據維持。
- **必須不變**：保留原房中未離開的原成員 ID 及分配席位；以回傳或有效成員唯讀值比對。
- **預期 Red**：改請求仍以原操作 ID 得到成功結果。
- **需求依據**：FR-016
- **斷言來源**：FR-016；OpenAPI 總則及 D1；[原選案](selected.md)。

#### C09 用新的 operationId 再加入原房（B01）

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「雙席等候房」。同憑證已在等候房。
- **輸入**：小華用新 ID、nickname=小華、code=K 再加入。 依合約送各自 Bearer，join：operationId、code=該房 K、nickname=具名訪客。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.members(R)。
- **預期輸出**：409 ALREADY_JOINED，保留原席。
- **必須不變**：保留原房中未離開的原成員 ID 及分配席位；以回傳或有效成員唯讀值比對。
- **預期 Red**：同一憑證多取得一個座位。
- **需求依據**：FR-002、FR-016
- **斷言來源**：FR-002、FR-016；OpenAPI joinRoom；[原選案](selected.md)。

#### C12 小明準備兩次（B02）

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「雙席等候房」。小明建房，小華已入房，尚未開局。
- **輸入**：小明用新 ID 準備後重送；小華以自己的新 ID 準備後重送。查同局空盤與先手。 依合約送各自 Bearer，ready：body 含 operationId。
- **觀測通道**：命令回應／公開回傳。
- **預期輸出**：單席無棋局，雙席只開一盤空局；局識別與先手一致
- **必須不變**：保留原房中未離開的原成員 ID 及分配席位；以回傳或有效成員唯讀值比對。
- **預期 Red**：單席準備已有棋局。
- **需求依據**：FR-003、FR-016、US1-3
- **斷言來源**：FR-003、FR-016、US1-3；OpenAPI markReady；[原選案](selected.md)。

#### C13 兩席準備重疊（B02）

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「雙席等候房」。小明建房，小華已入房，尚未開局。
- **輸入**：兩席各用新 ID 重疊準備，小明同時重送原 ID；另獨立重建同前提，用小美原憑證送新 ID。 依合約送各自 Bearer，ready：body 含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.members(R)。
- **預期輸出**：只有一局，收據可重播，房外憑證的獨立請求被拒
- **必須不變**：保留原房中未離開的原成員 ID 及分配席位；以回傳或有效成員唯讀值比對。
- **預期 Red**：重疊準備出現兩個局 ID。
- **需求依據**：FR-003、FR-016
- **斷言來源**：FR-003、FR-016；OpenAPI markReady；[原選案](selected.md)。

#### C15 小華離開後小美入房（B03）

- **類型**：TDD Slice
- **介面／seam**：B3、B1／POST /api/online/rooms/{roomId}/leave；POST /api/online/rooms/join
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「雙席等候房」。小明建房，小華已入房，尚未開局，只有小明已準備。
- **輸入**：小華以新 ID 主動離開；小美以新 ID、nickname=小美、code=K 入房；小華重送離開。另一房最後一席離開後，以該房碼再試加入。 依合約送各自 Bearer，join：operationId、code=該房 K、nickname=具名訪客；leave：body 含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.members(R)。
- **預期輸出**：小明留原座且準備清除，小美補位；重送原收據、room 為 null；關房碼回 ROOM_NOT_FOUND 成功狀態依比對方式；以原回應或公開讀值判定。
- **必須不變**：保留原房中未離開的原成員 ID 及分配席位；以回傳或有效成員唯讀值比對。
- **預期 Red**：等候房有人離開後空位無法加入。
- **需求依據**：FR-007、FR-016、US1-7
- **斷言來源**：FR-007、FR-016、US1-7；OpenAPI leaveRoom／joinRoom；[原選案](selected.md)。

#### C18 小明、小華依序投第 1 欄（B04）

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST /api/online/rooms/{roomId}/moves；POST /api/online/rooms/{roomId}/sync
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「雙席空盤」。兩席時鐘固定在線，空盤，小明先手。
- **輸入**：小明先送 (G,1,1)，成功後小華送 (G,2,1)。各用新 ID，兩席再讀當前快照。 依合約送各自 Bearer，落子三元組依序為 gameId、turnNumber、columnNumber，body 另含 operationId；sync 無 body。
- **觀測通道**：命令回應／公開回傳。
- **預期輸出**：底列到第 2 列各一顆，手數 2，又輪小明；雙席同局 成功狀態依比對方式；以原回應或公開讀值判定。
- **必須不變**：原局 ID 與先手；任何原已確認前綴棋步及原格位不變。
- **預期 Red**：第二手仍在底列並蓋過首棋。
- **需求依據**：FR-004、FR-005、US1-4
- **斷言來源**：FR-004、FR-005、US1-4；OpenAPI playMove／syncRoom；[原選案](selected.md)。

#### C19 小明送 第 2 手第 2 欄（B05a）

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；首讀 OnlineRoomStore.savedGame(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。兩席在線，已下第 1 手，小華當前。
- **輸入**：小明送 (G,2,2)。 依合約送各自 Bearer，落子三元組依序為 gameId、turnNumber、columnNumber，body 另含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)。
- **預期輸出**：409 WRONG_TURN；不新增棋步、不改當前存有的棋局結果
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 既有結果及勝方相同。
- **預期 Red**：不合法行棋回 200 或使已存棋步／結果改變。
- **需求依據**：FR-005、FR-016、US1-5
- **斷言來源**：FR-005、FR-016、US1-5；OpenAPI playMove；research.md §3；[原選案](selected.md)。

#### C20 小華送 第 1 手以及第 3 手（獨立還原）第 2 欄（B05b）

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；首讀 OnlineRoomStore.savedGame(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。兩席在線，已下第 1 手，小華當前。
- **輸入**：小華分別送 (G,1,2)、(G,3,2)，各由相同一手盤重置。 依合約送各自 Bearer，落子三元組依序為 gameId、turnNumber、columnNumber，body 另含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)。
- **預期輸出**：409 STALE_TURN；不新增棋步、不改當前存有的棋局結果
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 既有結果及勝方相同。
- **預期 Red**：不合法行棋回 200 或使已存棋步／結果改變。
- **需求依據**：FR-005、FR-016、US1-5
- **斷言來源**：FR-005、FR-016、US1-5；OpenAPI playMove；research.md §3；[原選案](selected.md)。

#### C21 小華送 另一房棋局識別（B05b）

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；首讀 OnlineRoomStore.savedGame(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。兩席在線，已下第 1 手，小華當前。
- **輸入**：小華送 (另一房實際 G,2,2)。 依合約送各自 Bearer，落子三元組依序為 gameId、turnNumber、columnNumber，body 另含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)。
- **預期輸出**：409 STALE_TURN；不新增棋步、不改當前存有的棋局結果
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 既有結果及勝方相同。
- **預期 Red**：不合法行棋回 200 或使已存棋步／結果改變。
- **需求依據**：FR-005、FR-016、US1-5
- **斷言來源**：FR-005、FR-016、US1-5；OpenAPI playMove；research.md §3；[原選案](selected.md)。

#### C22 小明送 第 7 手第 3 欄（B05c）

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；首讀 OnlineRoomStore.savedGame(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「滿欄盤」。兩席在線，前 6 手均落第 3 欄且無勝方，小明當前。
- **輸入**：小明送 (G,7,3)。 依合約送各自 Bearer，落子三元組依序為 gameId、turnNumber、columnNumber，body 另含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)。
- **預期輸出**：409 COLUMN_FULL；不新增棋步、不改當前存有的棋局結果
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 既有結果及勝方相同。
- **預期 Red**：不合法行棋回 200 或使已存棋步／結果改變。
- **需求依據**：FR-005、FR-016、US1-5
- **斷言來源**：FR-005、FR-016、US1-5；OpenAPI playMove；research.md §3；[原選案](selected.md)。

#### C23 小明送 第 1 手第 0 或 8 欄（B05d）

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；首讀 OnlineRoomStore.savedGame(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「雙席空盤」。兩席在線且空盤，小明當前。
- **輸入**：小明分別送 (G,1,0) 與 (G,1,8)，各自空盤。 依合約送各自 Bearer，落子三元組依序為 gameId、turnNumber、columnNumber，body 另含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)。
- **預期輸出**：400 INVALID_COLUMN；不新增棋步、不改當前存有的棋局結果
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 既有結果及勝方相同。
- **預期 Red**：不合法行棋回 200 或使已存棋步／結果改變。
- **需求依據**：FR-005、FR-016、US1-5
- **斷言來源**：FR-005、FR-016、US1-5；OpenAPI playMove；research.md §3；[原選案](selected.md)。

#### C24 小華送 新操作識別（B05e）

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；首讀 OnlineRoomStore.savedGame(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「七手盤」。已確認 1、2 交替七手小明勝。
- **輸入**：小華用新 ID 送 (G,8,2)。 依合約送各自 Bearer，落子三元組依序為 gameId、turnNumber、columnNumber，body 另含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)。
- **預期輸出**：409 GAME_FINISHED；不新增棋步、不改當前存有的棋局結果
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 既有結果及勝方相同。
- **預期 Red**：不合法行棋回 200 或使已存棋步／結果改變。
- **需求依據**：FR-005、FR-016、US1-5
- **斷言來源**：FR-005、FR-016、US1-5；OpenAPI playMove；research.md §3；[原選案](selected.md)。

#### C25 持有效外房憑證的小美送 第 2 手第 2 欄（B05f）

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；首讀 OnlineRoomStore.savedGame(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。兩席在線，已下第 1 手。
- **輸入**：房外小美持自己的有效憑證送 (G,2,2)。 依合約送各自 Bearer，落子三元組依序為 gameId、turnNumber、columnNumber，body 另含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)。
- **預期輸出**：403 ROOM_FORBIDDEN；不新增棋步、不改當前存有的棋局結果
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 既有結果及勝方相同。
- **預期 Red**：不合法行棋回 200 或使已存棋步／結果改變。
- **需求依據**：FR-005、FR-016、US1-5
- **斷言來源**：FR-005、FR-016、US1-5；OpenAPI playMove；research.md §3；[原選案](selected.md)。

#### C26 小明送 提供有效形狀的棋局識別（B05g）

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；首讀 OnlineRoomStore.savedGame(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「雙席等候房」。兩席未準備。
- **輸入**：小明送 (00000000-0000-4000-8000-000000000042,1,1)，使用格式有效且未分配的局識別。 依合約送各自 Bearer，落子三元組依序為 gameId、turnNumber、columnNumber，body 另含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)。
- **預期輸出**：409 GAME_UNAVAILABLE；不新增棋步、不改當前存有的棋局結果
- **必須不變**：savedGame 仍為空，原等候房雙席維持。
- **預期 Red**：不合法行棋回 200 或使已存棋步／結果改變。
- **需求依據**：FR-005、FR-016、US1-5
- **斷言來源**：FR-005、FR-016、US1-5；OpenAPI playMove；research.md §3；[原選案](selected.md)。

#### C27 並行提交同一合法第 1 手兩次（B04）

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；首讀 OnlineRoomStore.savedGame(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「雙席空盤」。兩席在線，空盤，小明當前。
- **輸入**：小明以同 ID 重疊送 (G,1,1) 兩次，再以新 ID 送相同棋步。 依合約送各自 Bearer，落子三元組依序為 gameId、turnNumber、columnNumber，body 另含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)。
- **預期輸出**：同操作同收據只走一步；新操作因手數過時或輪次失效被拒，棋步仍一筆 成功狀態依比對方式；以原回應或公開讀值判定。
- **必須不變**：原局 ID 與先手；任何原已確認前綴棋步及原格位不變。
- **預期 Red**：新 ID 的舊手被確認成第二筆棋。
- **需求依據**：FR-005、FR-016、SC-003
- **斷言來源**：FR-005、FR-016、SC-003；OpenAPI playMove；[原選案](selected.md)。

#### C28 交替依欄序 1 2 1 2 1 2 1 落子（B06）

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；OnlineRoomStore.savedGame(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「雙席空盤」。雙席在線，空盤、先手由回應決定。
- **輸入**：依欄序 1、2、1、2、1、2、1 落子，turnNumber=1 起逐手加一且各用新 ID；末手以原憑證、原 ID 與原輸入重播。 依合約送各自 Bearer，落子三元組依序為 gameId、turnNumber、columnNumber，body 另含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)。
- **預期輸出**：末手前為 in_progress；第 7 手落在第 1 欄、自底第 4 列，保存 connect_four，勝方為末手玩家。重播回原收據，棋步清單恰為該欄序。
- **必須不變**：原局 ID 與先手；任何原已確認前綴棋步及原格位不變。
- **預期 Red**：最後一手後保存值與「connect_four，勝方為末手玩家」不符。
- **需求依據**：FR-006、FR-015、FR-016、US1-6
- **斷言來源**：FR-006、FR-015、FR-016、US1-6；OpenAPI playMove；[原選案](selected.md)。

#### C30 交替依欄序 5 3 6 3 7 6 7 6 6 5 1 7 4 落子（B06）

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；OnlineRoomStore.savedGame(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「雙席空盤」。雙席在線，空盤、先手由回應決定。
- **輸入**：依欄序 5、3、6、3、7、6、7、6、6、5、1、7、4 落子，turnNumber=1 起逐手加一且各用新 ID；末手以原憑證、原 ID 與原輸入重播。 依合約送各自 Bearer，落子三元組依序為 gameId、turnNumber、columnNumber，body 另含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)。
- **預期輸出**：末手前為 in_progress；第 13 手落在第 4 欄、自底第 1 列，保存 connect_four，勝方為末手玩家。重播回原收據，棋步清單恰為該欄序。
- **必須不變**：原局 ID 與先手；任何原已確認前綴棋步及原格位不變。
- **預期 Red**：最後一手後保存值與「connect_four，勝方為末手玩家」不符。
- **需求依據**：FR-006、FR-015、FR-016、US1-6
- **斷言來源**：FR-006、FR-015、FR-016、US1-6；OpenAPI playMove；[原選案](selected.md)。

#### C32 交替依欄序 3 6 4 5 6 5 4 7 5 6 3 5 6 落子（B06）

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；OnlineRoomStore.savedGame(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「雙席空盤」。雙席在線，空盤、先手由回應決定。
- **輸入**：依欄序 3、6、4、5、6、5、4、7、5、6、3、5、6 落子，turnNumber=1 起逐手加一且各用新 ID；末手以原憑證、原 ID 與原輸入重播。 依合約送各自 Bearer，落子三元組依序為 gameId、turnNumber、columnNumber，body 另含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)。
- **預期輸出**：末手前為 in_progress；第 13 手落在第 6 欄、自底第 4 列，保存 connect_four，勝方為末手玩家。重播回原收據，棋步清單恰為該欄序。
- **必須不變**：原局 ID 與先手；任何原已確認前綴棋步及原格位不變。
- **預期 Red**：最後一手後保存值與「connect_four，勝方為末手玩家」不符。
- **需求依據**：FR-006、FR-015、FR-016、US1-6
- **斷言來源**：FR-006、FR-015、FR-016、US1-6；OpenAPI playMove；[原選案](selected.md)。

#### C34 交替依欄序 4 7 2 5 5 3 6 3 4 3 4 1 3 落子（B06）

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；OnlineRoomStore.savedGame(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「雙席空盤」。雙席在線，空盤、先手由回應決定。
- **輸入**：依欄序 4、7、2、5、5、3、6、3、4、3、4、1、3 落子，turnNumber=1 起逐手加一且各用新 ID；末手以原憑證、原 ID 與原輸入重播。 依合約送各自 Bearer，落子三元組依序為 gameId、turnNumber、columnNumber，body 另含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)。
- **預期輸出**：末手前為 in_progress；第 13 手落在第 3 欄、自底第 4 列，保存 connect_four，勝方為末手玩家。重播回原收據，棋步清單恰為該欄序。
- **必須不變**：原局 ID 與先手；任何原已確認前綴棋步及原格位不變。
- **預期 Red**：最後一手後保存值與「connect_four，勝方為末手玩家」不符。
- **需求依據**：FR-006、FR-015、FR-016、US1-6
- **斷言來源**：FR-006、FR-015、FR-016、US1-6；OpenAPI playMove；[原選案](selected.md)。

#### C36 交替依欄序 4 4 2 7 6 1 2 2 5 3 7 7 2 5 2 3 4…（B06）

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；OnlineRoomStore.savedGame(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「雙席空盤」。雙席在線，空盤、先手由回應決定。
- **輸入**：依欄序 4、4、2、7、6、1、2、2、5、3、7、7、2、5、2、3、4、2、5、4、5、5、6、3、4、7、4、1、7、5、3、7、1、6、6、6、6、3、1、3、1、1 落子，turnNumber=1 起逐手加一且各用新 ID；末手以原憑證、原 ID 與原輸入重播。 依合約送各自 Bearer，落子三元組依序為 gameId、turnNumber、columnNumber，body 另含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)。
- **預期輸出**：末手前為 in_progress；第 42 手落在第 1 欄、自底第 6 列，保存 draw，無勝方。重播回原收據，棋步清單恰為該欄序。
- **必須不變**：原局 ID 與先手；任何原已確認前綴棋步及原格位不變。
- **預期 Red**：最後一手後保存值與「draw，無勝方」不符。
- **需求依據**：FR-006、FR-015、FR-016、US1-6
- **斷言來源**：FR-006、FR-015、FR-016、US1-6；OpenAPI playMove；[原選案](selected.md)。

#### C38 交替依欄序 4 7 3 7 2 5 3 4 7 1 2 3 3 4 1 7 1…（B06）

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；OnlineRoomStore.savedGame(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「雙席空盤」。雙席在線，空盤、先手由回應決定。
- **輸入**：依欄序 4、7、3、7、2、5、3、4、7、1、2、3、3、4、1、7、1、2、5、1、1、1、2、4、6、7、5、5、6、7、4、6、6、4、6、6、2、3、5、2、3、5 落子，turnNumber=1 起逐手加一且各用新 ID；末手以原憑證、原 ID 與原輸入重播。 依合約送各自 Bearer，落子三元組依序為 gameId、turnNumber、columnNumber，body 另含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)。
- **預期輸出**：末手前為 in_progress；第 42 手落在第 5 欄、自底第 6 列，保存 connect_four，勝方為末手玩家。重播回原收據，棋步清單恰為該欄序。
- **必須不變**：原局 ID 與先手；任何原已確認前綴棋步及原格位不變。
- **預期 Red**：最後一手後保存值與「connect_four，勝方為末手玩家」不符。
- **需求依據**：FR-006、FR-015、FR-016、US1-6
- **斷言來源**：FR-006、FR-015、FR-016、US1-6；OpenAPI playMove；[原選案](selected.md)。

#### Acceptance Journey

#### J01 雙頁七手直連四（C40、C41）

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／UI O1→O2
- **意圖**：防止完整使用者流程失去共同確認的狀態。
- **前置條件**：空庫與訪客；小明、小華在隔離的兩個前景頁。
- **輸入**：
  1. 小明選「線上雙人」，輸入「小明」按「建立房間」。
  2. 小華選「線上雙人」，輸入「小華」與回傳房碼 K，按「加入房間」。
  3. 小明按「準備」，小華接著按「準備」。
  4. 依開局回應取得先手，兩頁交替依欄 1、2、1、2、1、2、1 落子。每手確認並在兩頁比對後才送下一手；第 1 手以落子成功回應為計時起點。
- **觀測通道**：落子成功回應、雙頁同一單調時鐘的畫面事件、棋子、回合與欄按鈕。
- **預期輸出**：
  1. 顯示系統房碼及小明原座，等待朋友。
  2. 兩頁同房，各自對應不同座位。
  3. 只建立同一局，兩頁棋盤全空且先手相同。
  4. 逐手兩頁棋子、手數與回合一致，只有當前玩家可選合法欄。對手同時看到第 1 手及新回合的時間差 ≤ 2 秒。第 7 手為先手直連四，兩頁勝方同為先手且各欄停用。
- **必須不變**：建房成功後沿用同一房，加入確認後兩席身分固定；後續各手保留前手已確認棋子。
- **預期 Red**：對手在成功確認 2 秒後仍未同時看到第 1 手與新回合，或第 7 手後仍有可用欄。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、US1-1、US1-3、US1-4、US1-6、SC-001、NFR-001、SC-002
- **斷言來源**：FR-001、FR-003、FR-004、FR-006、US1-1、US1-3、US1-4、US1-6、SC-001、NFR-001、SC-002；OpenAPI playMove；UI O1–O2；research §2、§4；[原選案](selected.md)。

#### 前端 TDD Slice

#### C42 依序交付同房 revision 8 及他房更高 revision（F01）

- **類型**：TDD Slice
- **介面／seam**：F2／四子棋畫面 F2
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。頁面已顯示同房 revision 9。
- **輸入**：兩個獨立分支先顯示本房 revision 9、手數 1；其後分別交付同房 revision 8 空盤及他房 revision 10 空盤。
- **觀測通道**：可見畫面、文字、棋盤格及控制項狀態。
- **預期輸出**：棋盤、手數、當前玩家和欄位可用性保留本房 revision 9
- **必須不變**：本房原可見棋盤、手數、回合和欄位可用性。
- **預期 Red**：原第 1 手被空盤覆蓋。
- **需求依據**：FR-004、US1-4
- **斷言來源**：FR-004、US1-4；UI §3.4、§5；[原選案](selected.md)。

#### C43 檢查小華的欄按鈕（F01）

- **類型**：TDD Slice
- **介面／seam**：F2／四子棋畫面 F2
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「滿欄盤」。已開局，小明回合，欄 3 已滿。
- **輸入**：小華查看各欄；小明嘗試選第 3 欄，再以鍵盤送第 2 欄。先觀察尚在確認中的畫面，再交付回應。
- **觀測通道**：可見畫面、文字、棋盤格及控制項狀態。
- **預期輸出**：小華無可用欄，小明滿欄不可選；待確認前保留舊盤且暫停輸入
- **必須不變**：確認回應前原六手棋盤。
- **預期 Red**：確認中欄位仍可提交。
- **需求依據**：FR-004、FR-005、FR-016
- **斷言來源**：FR-004、FR-005、FR-016；UI O2、§4–5；[原選案](selected.md)。

#### C44 分別進入「同機雙人」與「人機對戰」（F02）

- **類型**：TDD Slice
- **介面／seam**：F1／四子棋畫面 F1
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「空庫與訪客」。模式選單。
- **輸入**：分別進入「同機雙人」與「人機對戰」；空盤試一手於第 1 欄
- **觀測通道**：可見畫面、文字、棋盤格及控制項狀態。
- **預期輸出**：同機紅黃輪替；人機顯示電腦席位並在電腦走棋時停止玩家輸入
- **必須不變**：無；開始時沒有已建立的房間或棋局。
- **預期 Red**：人機走棋中仍可送出玩家第二手。
- **需求依據**：FR-017、US1-8
- **斷言來源**：FR-017、US1-8；UI O5、§4；[原選案](selected.md)。

#### C45 進房並落出紅黃各一顆（F02）

- **類型**：TDD Slice
- **介面／seam**：F1、F2／四子棋畫面 F1／F2
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「雙席空盤」。從模式選單開啟「線上雙人」。
- **輸入**：進房並落出紅黃各一顆，讀取畫面樣式
- **觀測通道**：可見畫面、文字、棋盤格及控制項狀態。
- **預期輸出**：背景 #0B1630，紅棋 #F76472，黃棋 #FFD15C，採 UI §2 的系統 sans-serif 字體組合
- **必須不變**：原房與座位的可見歸屬維持。
- **預期 Red**：黃棋顯示為與 #FFD15C 不同的色碼。
- **需求依據**：FR-018、US1-8
- **斷言來源**：FR-018、US1-8；UI §2；[原選案](selected.md)。

#### C46 小美用畫面「加入房間」分別送兩個已取得的房碼（F03）

- **類型**：TDD Slice
- **介面／seam**：F1／四子棋畫面 F1
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「雙席等候房」。兩席滿房及已關房各一個。
- **輸入**：小美用畫面「加入房間」分別送兩個已取得的房碼
- **觀測通道**：可見畫面、文字、棋盤格及控制項狀態。
- **預期輸出**：顯示「房間已滿」及「找不到房間，或房碼已失效」
- **必須不變**：小美仍在入房表單。
- **預期 Red**：滿房畫面顯示房碼失效。
- **需求依據**：FR-002、FR-007、US1-2
- **斷言來源**：FR-002、FR-007、US1-2；UI §4–5；[原選案](selected.md)。

### US2

#### 資料庫 TDD Slice

#### C47 在獨立測試房中（D05）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync + OnlineRoomStore.members(roomId)
- **意圖**：防止 5 秒暫離門檻的取樣偏差。
- **前置條件**：Fixture「一手盤」。原席位小明、小華，已開局，小明先下第 1 欄，輪到小華，只啟動資料庫；小明在 t0 當下離線，小華以原身分維持在線。
- **輸入**：各獨立房在 t0+4.999999、5、5.000001 秒，以小華呼叫 sync(R, 原 tokenHash, 該時刻 Clock)。第三分支在 t0+1 秒先讓小華同步。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：5 秒前可行棋，達 5 秒起等待；僅小華最後在線變更；棋步保持 依指定時點分別核對 playing、paused、paused；小華的 lastSeenAt 等於發起時刻。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 非本次同步的原席最後在線不變。
- **預期 Red**：已達 5 秒仍回 playing。
- **需求依據**：FR-009、FR-010
- **斷言來源**：FR-009、FR-010；OpenAPI syncRoom；DBML D3；research.md §3–4；research §3–4 公開 Store 與測試環境；[原選案](selected.md)。

#### C48 小明於 t0+29.999999 秒同步（D05）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync + OnlineRoomStore.members(roomId)
- **意圖**：防止 30 秒前拒絕原席續期。
- **前置條件**：Fixture「一手盤」。原席位小明、小華，已開局，小明先下第 1 欄，輪到小華，僅啟動資料庫，雙席期限尚存。
- **輸入**：小華於 t0+29 秒維持在線；小明在 t0+29.999999 秒呼叫 sync(R, 原 tokenHash, 該時刻 Clock)。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：原席返回且小明續期，棋步及當前小華輪次保持 小明的 lastSeenAt 精確等於 t0+29.999999 秒；小華仍為 t0+29 秒。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 非本次同步的原席最後在線不變。
- **預期 Red**：合法返回回傳非原席或沒有續期。
- **需求依據**：FR-010、FR-011
- **斷言來源**：FR-010、FR-011；OpenAPI syncRoom；DBML D3；research.md §3–4；research §3–4 公開 Store 與測試環境；[原選案](selected.md)。

#### C49 固定時鐘後只執行一次定時評估入口（D06）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms(Clock) + OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。原席位小明、小華，已開局，小明先下第 1 欄，輪到小華；小明距最後在線 5 秒，小華仍在線；只啟動資料庫。
- **輸入**：小明 t0，小華 t0+4 秒最後確認；t0+5 秒只呼叫 assessRooms(該時刻 Clock) 一次。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：5 秒：不應裁定；保存時間、已有棋步不變。公開唯讀方法未證實可讀房間 paused 只讀保存值可證 in_progress 及原棋步；房間 paused 需由公開回應觀察，唯讀 Store 不支持斷言其已提交。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：5 秒就保存終局。
- **需求依據**：FR-009、FR-010、FR-015、FR-016
- **斷言來源**：FR-009、FR-010、FR-015、FR-016；plan.md B3；research.md §3–4；research §3–4 公開 Store 與測試環境；[原選案](selected.md)。

#### C50 固定時鐘後只執行一次定時評估入口（D06）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms(Clock) + OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。原席位小明、小華，已開局，小明先下第 1 欄，輪到小華；小明距最後在線 30 秒，小華仍在線；只啟動資料庫。
- **輸入**：小明 t0、小華 t0+29 秒最後確認；t0+30 秒只呼叫 assessRooms(該時刻 Clock) 一次。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：單方到期：保存 timeout，小華勝；兩席最後確認在線與棋步不變
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：保存結果仍 in_progress。
- **需求依據**：FR-009、FR-010、FR-015、FR-016
- **斷言來源**：FR-009、FR-010、FR-015、FR-016；plan.md B3；research.md §3–4；research §3–4 公開 Store 與測試環境；[原選案](selected.md)。

#### C51 固定時鐘後只執行一次定時評估入口（D06）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms(Clock) + OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。原席位小明、小華，已開局，小明先下第 1 欄，輪到小華；小明距最後在線正好 30 秒，小華距最後在線 20 秒；只啟動資料庫。
- **輸入**：小明 t0、小華 t0+10 秒最後確認；t0+30 秒只呼叫 assessRooms(該時刻 Clock) 一次。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：到期但對方仍離線：保留 in_progress，兩在線時間不變，等小華回來或也到期 只讀保存值可證 in_progress 及原棋步；房間 paused 需由公開回應觀察，唯讀 Store 不支持斷言其已提交。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：對手尚未返回卻保存 timeout。
- **需求依據**：FR-009、FR-010、FR-015、FR-016
- **斷言來源**：FR-009、FR-010、FR-015、FR-016；plan.md B3；research.md §3–4；research §3–4 公開 Store 與測試環境；[原選案](selected.md)。

#### C52 固定時鐘後只執行一次定時評估入口（D06）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms(Clock) + OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。原席位小明、小華，已開局，小明先下第 1 欄，輪到小華；小明與小華距最後在線均已達 30 秒；只啟動資料庫。
- **輸入**：兩席最後確認同為 t0；t0+30 秒只呼叫 assessRooms(該時刻 Clock) 一次。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：雙方到期：保存 void，無勝方；兩席最後在線與棋步不變
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：兩席到期卻讀到有勝方。
- **需求依據**：FR-009、FR-010、FR-015、FR-016
- **斷言來源**：FR-009、FR-010、FR-015、FR-016；plan.md B3；research.md §3–4；research §3–4 公開 Store 與測試環境；[原選案](selected.md)。

#### C53 固定時鐘後只執行一次定時評估入口（D06）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms(Clock) + OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「七手盤」。原席位小明、小華，已開局，小明先下第 1 欄，輪到小華；七手已存小明直連四結果，隨後兩者到期；只啟動資料庫。
- **輸入**：兩席最後確認同為 t0；以七手盤置備後關掉 HTTP，在 t0+30 秒只呼叫 assessRooms(該時刻 Clock) 一次。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：終局後：仍是 connect_four、小明勝，原棋步不變
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：時間評估覆蓋既存 connect_four。
- **需求依據**：FR-009、FR-010、FR-015、FR-016
- **斷言來源**：FR-009、FR-010、FR-015、FR-016；plan.md B3；research.md §3–4；research §3–4 公開 Store 與測試環境；[原選案](selected.md)。

#### C66 以小華的 tokenHash 送第 2 手第 2 欄（B08）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play + OnlineRoomStore.savedGame(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。原席位小明、小華，已開局，小明先下第 1 欄，輪到小華；隔離 HTTP 及排程，小明剛滿 5 秒，小華仍在線且當前。
- **輸入**：於 t0+5 秒執行 play(R, 小華 tokenHash, 新 ID, 摘要, G, 2, 2, 該時刻)。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：拒絕且仍為原第 1 手；能檢查寫入，但 paused 的持久化讀取尚無證據 只讀保存值可證 in_progress 及原棋步；房間 paused 需由公開回應觀察，唯讀 Store 不支持斷言其已提交。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：隔離命令在暫停時仍保存第二手。
- **需求依據**：FR-009
- **斷言來源**：FR-009；OpenAPI playMove；research.md §3–4；research §3–4 公開 Store 與測試環境；[原選案](selected.md)。

#### C90 小明以原憑證對應 tokenHash送合法第 2 手第 2 欄（U2落子x）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。小明 t0 最後在線且現在 t0+30；小華最後在線 t0+29；只下第 1 手且輪到小明；由另一原席先手落第 1 欄；使用同一獨立 MySQL 容器但不開 HTTP，建立前提後沒有其他寫入者。
- **輸入**：小明以原身分送新 ID 的 (G,2,2)。 僅在 t0+30 秒 呼叫 `play(R, 原 tokenHash, 新 ID, 原摘要, G, 2, 2, 該時點)`，首讀前無其他寫入者。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：到期者 逾期拒絕；保存 timeout、小華勝，原棋步不變，未離開的席位最後在線時間不變；原席、角色與時間一致，傳輸錯誤碼由 HTTP 驗證
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：首讀得到 in_progress 或不同的勝方。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4；[原選案](selected.md)。

#### C95 小明以原憑證對應 tokenHash主動離房（U2離開x）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。小明 t0 最後在線且現在 t0+30；小華最後在線 t0+29；只下第 1 手，原盤未終局；使用同一獨立 MySQL 容器但不開 HTTP，建立前提後沒有其他寫入者。
- **輸入**：小明以原身分與新 ID 提交離房。 僅在 t0+30 秒 呼叫 `leave(R, 原 tokenHash, 新 ID, 原摘要, 該時點 Clock)`，首讀前無其他寫入者。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：到期者 逾期拒絕；保存 timeout、小華勝，原棋步不變，未離開的席位最後在線時間不變；原席、角色與時間一致，傳輸錯誤碼由 HTTP 驗證
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：首讀得到 in_progress 或不同的勝方。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4；[原選案](selected.md)。

#### C100 小明以原憑證對應 tokenHash發起首次同步（U2同步x）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。小明 t0 最後在線且現在 t0+30；小華最後在線 t0+29；只下第 1 手，原盤未終局；使用同一獨立 MySQL 容器但不開 HTTP，建立前提後沒有其他寫入者。
- **輸入**：小明以原身分在指定時刻發起首次同步。 僅在 t0+30 秒 呼叫 `sync(R, 原 tokenHash, 該時點 Clock)`，首讀前無其他寫入者。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：回應可讀，保留同一成員且 lastSeenAt 不更新（HTTP 配對案驗 canAct=false），原確認時間不變；保存 timeout、小華勝，原棋步不變；原席、角色與時間一致，傳輸錯誤碼由 HTTP 驗證
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：首讀得到 in_progress 或不同的勝方。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4；[原選案](selected.md)。

#### C108 小華以原憑證對應 tokenHash送合法第 2 手第 2 欄（U2落子o）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。小明 t0 最後在線且現在 t0+30；小華最後在線 t0+29；只下第 1 手且輪到小華；由另一原席先手落第 1 欄；使用同一獨立 MySQL 容器但不開 HTTP，建立前提後沒有其他寫入者。
- **輸入**：小華以原身分送新 ID 的 (G,2,2)。 僅在 t0+30 秒 呼叫 `play(R, 原 tokenHash, 新 ID, 原摘要, G, 2, 2, 該時點)`，首讀前無其他寫入者。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：終局拒絕；保存 timeout、小華勝，原棋步不變，未離開的席位最後在線時間不變；原席、角色與時間一致，傳輸錯誤碼由 HTTP 驗證
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：首讀得到 in_progress 或不同的勝方。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4；[原選案](selected.md)。

#### C113 小華以原憑證對應 tokenHash主動離房（U2離開o）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。小明 t0 最後在線且現在 t0+30；小華最後在線 t0+29；只下第 1 手，原盤未終局；使用同一獨立 MySQL 容器但不開 HTTP，建立前提後沒有其他寫入者。
- **輸入**：小華以原身分與新 ID 提交離房。 僅在 t0+30 秒 呼叫 `leave(R, 原 tokenHash, 新 ID, 原摘要, 該時點 Clock)`，首讀前無其他寫入者。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：合資格離房成功且保留已達成的 timeout；保存 timeout、小華勝，原棋步不變，未離開的席位最後在線時間不變；原席、角色與時間一致，傳輸錯誤碼由 HTTP 驗證
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 仍具有效席位的成員最後在線不變。
- **預期 Red**：首讀得到 in_progress 或不同的勝方。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4；[原選案](selected.md)。

#### C118 小華以原憑證對應 tokenHash發起首次同步（U2同步o）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。小明 t0 最後在線且現在 t0+30；小華最後在線 t0+29；只下第 1 手，原盤未終局；使用同一獨立 MySQL 容器但不開 HTTP，建立前提後沒有其他寫入者。
- **輸入**：小華以原身分在指定時刻發起首次同步。 僅在 t0+30 秒 呼叫 `sync(R, 原 tokenHash, 該時點 Clock)`，首讀前無其他寫入者。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：回傳新快照；到期席時間不變，僅未到期的訪客可更新；保存 timeout、小華勝，原棋步不變；原席、角色與時間一致，傳輸錯誤碼由 HTTP 驗證
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 非本次同步的原席最後在線不變。
- **預期 Red**：首讀得到 in_progress 或不同的勝方。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4；[原選案](selected.md)。

#### C126 小明以原憑證對應 tokenHash送合法第 2 手第 2 欄（U2落子w）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。小明 t0 最後在線且現在 t0+30；小華最後在線 t0+10；只下第 1 手且輪到小明；由另一原席先手落第 1 欄；使用同一獨立 MySQL 容器但不開 HTTP，建立前提後沒有其他寫入者。
- **輸入**：小明以原身分送新 ID 的 (G,2,2)。 僅在 t0+30 秒 呼叫 `play(R, 原 tokenHash, 新 ID, 原摘要, G, 2, 2, 該時點)`，首讀前無其他寫入者。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：到期者 逾期拒絕；保存 in_progress、繼續等候，原棋步不變，未離開的席位最後在線時間不變；原席、角色與時間一致，傳輸錯誤碼由 HTTP 驗證 只讀保存值可證 in_progress 及原棋步；房間 paused 需由公開回應觀察，唯讀 Store 不支持斷言其已提交。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：首讀出現新增的第 2 手。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4；[原選案](selected.md)。

#### C132 小明以原憑證對應 tokenHash主動離房（U2離開w）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。小明 t0 最後在線且現在 t0+30；小華最後在線 t0+10；只下第 1 手，原盤未終局；使用同一獨立 MySQL 容器但不開 HTTP，建立前提後沒有其他寫入者。
- **輸入**：小明以原身分與新 ID 提交離房。 僅在 t0+30 秒 呼叫 `leave(R, 原 tokenHash, 新 ID, 原摘要, 該時點 Clock)`，首讀前無其他寫入者。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：到期者 逾期拒絕；保存 in_progress、繼續等候，原棋步不變，未離開的席位最後在線時間不變；原席、角色與時間一致，傳輸錯誤碼由 HTTP 驗證 只讀保存值可證 in_progress 及原棋步；房間 paused 需由公開回應觀察，唯讀 Store 不支持斷言其已提交。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：已到期小明的原座被這次離房釋出。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4；[原選案](selected.md)。

#### C138 小明以原憑證對應 tokenHash發起首次同步（U2同步w）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。小明 t0 最後在線且現在 t0+30；小華最後在線 t0+10；只下第 1 手，原盤未終局；使用同一獨立 MySQL 容器但不開 HTTP，建立前提後沒有其他寫入者。
- **輸入**：小明以原身分在指定時刻發起首次同步。 僅在 t0+30 秒 呼叫 `sync(R, 原 tokenHash, 該時點 Clock)`，首讀前無其他寫入者。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：回應可讀，保留同一成員且 lastSeenAt 不更新（HTTP 配對案驗 canAct=false），原確認時間不變；保存 in_progress、繼續等候，原棋步不變；原席、角色與時間一致，傳輸錯誤碼由 HTTP 驗證
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：已到期小明的最後在線從 t0 變為 t0+30 秒。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4；[原選案](selected.md)。

#### C147 小華以原憑證對應 tokenHash送合法第 2 手第 2 欄（U2落子a）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。小明 t0 最後在線且現在 t0+30；小華最後在線 t0+10；只下第 1 手且輪到小華；由另一原席先手落第 1 欄；使用同一獨立 MySQL 容器但不開 HTTP，建立前提後沒有其他寫入者。
- **輸入**：小華以原身分送新 ID 的 (G,2,2)。 僅在 t0+30 秒 呼叫 `play(R, 原 tokenHash, 新 ID, 原摘要, G, 2, 2, 該時點)`，首讀前無其他寫入者。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：暫停拒絕；保存 in_progress、繼續等候，原棋步不變，未離開的席位最後在線時間不變；原席、角色與時間一致，傳輸錯誤碼由 HTTP 驗證 只讀保存值可證 in_progress 及原棋步；房間 paused 需由公開回應觀察，唯讀 Store 不支持斷言其已提交。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：首讀出現新增的第 2 手。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4；[原選案](selected.md)。

#### C153 仍合資格的暫離玩家主動離開（U2離開a）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。小明 t0 最後在線且現在 t0+30；小華最後在線 t0+10；只下第 1 手，原盤未終局；使用同一獨立 MySQL 容器但不開 HTTP，建立前提後沒有其他寫入者。
- **輸入**：小華以原身分與新 ID 提交離房。 僅在 t0+30 秒 呼叫 `leave(R, 原 tokenHash, 新 ID, 原摘要, 該時點 Clock)`，首讀前無其他寫入者。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：合資格小華離房成功，釋出小華席位。當時尚未形成逾時勝局，應保存 resignation、小明勝。原棋步不變，小明最後確認仍為 t0。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 仍具有效席位的成員最後在線不變。
- **預期 Red**：離房後首讀結果仍 in_progress 或勝方不是小明。
- **需求依據**：FR-010、FR-016、FR-008
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4；FR-008；OpenAPI leaveRoom 的暫停中合資格離開條款；[原選案](selected.md)。

#### C159 小華以原憑證對應 tokenHash發起首次同步（U2同步a）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。小明 t0 最後在線且現在 t0+30；小華最後在線 t0+10；只下第 1 手，原盤未終局；使用同一獨立 MySQL 容器但不開 HTTP，建立前提後沒有其他寫入者。
- **輸入**：小華以原身分在指定時刻發起首次同步。 僅在 t0+30 秒 呼叫 `sync(R, 原 tokenHash, 該時點 Clock)`，首讀前無其他寫入者。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：回傳新快照；到期席時間不變，僅未到期的訪客可更新；保存 timeout、小華勝，原棋步不變；原席、角色與時間一致，傳輸錯誤碼由 HTTP 驗證
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 非本次同步的原席最後在線不變。
- **預期 Red**：首讀得到 in_progress 或不同的勝方。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4；[原選案](selected.md)。

#### C168 小明以原憑證對應 tokenHash送合法第 2 手第 2 欄（U2落子v）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。兩席最後在線同為 t0，現在 t0+30；只下第 1 手且輪到小明；由另一原席先手落第 1 欄；使用同一獨立 MySQL 容器但不開 HTTP，建立前提後沒有其他寫入者。
- **輸入**：小明以原身分送新 ID 的 (G,2,2)。 僅在 t0+30 秒 呼叫 `play(R, 原 tokenHash, 新 ID, 原摘要, G, 2, 2, 該時點)`，首讀前無其他寫入者。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：到期者 逾期拒絕；保存 void、無勝方，原棋步不變，未離開的席位最後在線時間不變；原席、角色與時間一致，傳輸錯誤碼由 HTTP 驗證
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：首讀得到勝方或仍為 in_progress。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4；[原選案](selected.md)。

#### C173 小明以原憑證對應 tokenHash主動離房（U2離開v）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。兩席最後在線同為 t0，現在 t0+30；只下第 1 手，原盤未終局；使用同一獨立 MySQL 容器但不開 HTTP，建立前提後沒有其他寫入者。
- **輸入**：小明以原身分與新 ID 提交離房。 僅在 t0+30 秒 呼叫 `leave(R, 原 tokenHash, 新 ID, 原摘要, 該時點 Clock)`，首讀前無其他寫入者。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：到期者 逾期拒絕；保存 void、無勝方，原棋步不變，未離開的席位最後在線時間不變；原席、角色與時間一致，傳輸錯誤碼由 HTTP 驗證
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：首讀得到勝方或仍為 in_progress。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4；[原選案](selected.md)。

#### C178 小明以原憑證對應 tokenHash發起首次同步（U2同步v）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。兩席最後在線同為 t0，現在 t0+30；只下第 1 手，原盤未終局；使用同一獨立 MySQL 容器但不開 HTTP，建立前提後沒有其他寫入者。
- **輸入**：小明以原身分在指定時刻發起首次同步。 僅在 t0+30 秒 呼叫 `sync(R, 原 tokenHash, 該時點 Clock)`，首讀前無其他寫入者。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：回應可讀，保留同一成員且 lastSeenAt 不更新（HTTP 配對案驗 canAct=false），原確認時間不變；保存 void、無勝方，原棋步不變；原席、角色與時間一致，傳輸錯誤碼由 HTTP 驗證
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：首讀得到勝方或仍為 in_progress。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4；[原選案](selected.md)。

#### C186 以原 tokenHash、操作識別與請求摘要重播落子（U2r）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。相同原操作已確認，僅資料庫環境，原席小明正好到期。
- **輸入**：小明最後在線 t0、小華 t0+29 秒；t0+30 秒以 play(R, 原 tokenHash, 原 ID, 原摘要, G, 1, 1, 該時刻) 重播。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：原棋步收據不變，已保存 timeout、小華勝，僅一筆棋步；無續期
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：隔離重播返回原收據，但保存結果仍 in_progress。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；DBML D1–D3；research.md §3–4；[原選案](selected.md)。

#### 後端 TDD Slice

#### C56 小華以原憑證主動離房（B07）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave；首讀 OnlineRoomStore.savedGame(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。原席位小明、小華，已開局，小明先下第 1 欄，輪到小華；固定時鐘兩席均在線，小華輪到行棋。
- **輸入**：小華以原憑證主動離房，然後重送同操作 依合約送各自 Bearer，leave：body 含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：正常認輸：resignation，小明勝，棋步不變；重送原收據且 room 為 null 成功狀態依比對方式；以原回應或公開讀值判定。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 仍具有效席位的成員最後在線不變。
- **預期 Red**：離房後保存的既定結果或勝方不符，或重送收據不同。
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-1
- **斷言來源**：FR-008、FR-010、FR-015、FR-016、US2-1；OpenAPI leaveRoom；[原選案](selected.md)。

#### C58 小華以原憑證主動離房（B07）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave；首讀 OnlineRoomStore.savedGame(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。原席位小明、小華，已開局，小明先下第 1 欄，輪到小華；小華最後在線剛滿 5 秒且未達 30 秒，小明在線。
- **輸入**：小華以原憑證主動離房，然後重送同操作 依合約送各自 Bearer，leave：body 含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：當前玩家自己暫離：resignation，小明勝，小華命令不視為返回，棋步不變；重送原收據且 room 為 null 成功狀態依比對方式；以原回應或公開讀值判定。 確認原棋步順序及應保留的勝方。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 仍具有效席位的成員最後在線不變。
- **預期 Red**：離房後保存的既定結果或勝方不符，或重送收據不同。
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-1
- **斷言來源**：FR-008、FR-010、FR-015、FR-016、US2-1；OpenAPI leaveRoom；[原選案](selected.md)。

#### C60 小華以原憑證主動離房（B07）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave；首讀 OnlineRoomStore.savedGame(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。原席位小明、小華，已開局，小明先下第 1 欄，輪到小華；小明最後在線剛滿 5 秒且未達 30 秒，小華在線。
- **輸入**：小華以原憑證主動離房，然後重送同操作 依合約送各自 Bearer，leave：body 含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：當前玩家在線、對手暫離：resignation，小明勝，棋步不變；重送原收據且 room 為 null 成功狀態依比對方式；以原回應或公開讀值判定。 確認原棋步順序及應保留的勝方。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 仍具有效席位的成員最後在線不變。
- **預期 Red**：離房後保存的既定結果或勝方不符，或重送收據不同。
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-1
- **斷言來源**：FR-008、FR-010、FR-015、FR-016、US2-1；OpenAPI leaveRoom；[原選案](selected.md)。

#### C62 小華以原憑證主動離房（B07）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave；首讀 OnlineRoomStore.savedGame(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「七手盤」。原席位小明、小華，已開局，小明先下第 1 欄，輪到小華；第 7 手已確定小明直連四。
- **輸入**：小華以原憑證主動離房，然後重送同操作 依合約送各自 Bearer，leave：body 含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：已裁定離房：維持 connect_four、小明勝，棋步不變；重送原收據且 room 為 null 成功狀態依比對方式；以原回應或公開讀值判定。 確認原棋步順序及應保留的勝方。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 仍具有效席位的成員最後在線不變。
- **預期 Red**：離房後保存的既定結果或勝方不符，或重送收據不同。
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-1
- **斷言來源**：FR-008、FR-010、FR-015、FR-016、US2-1；OpenAPI leaveRoom；[原選案](selected.md)。

#### C64 小華送第 2 手第 2 欄（B08）

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；首讀 OnlineRoomStore.savedGame(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。原席位小明、小華，已開局，小明先下第 1 欄，輪到小華；小明最後在線剛滿 5 秒，小華仍在線且是當前玩家。
- **輸入**：小明距最後確認恰 5 秒；在線當前玩家小華送 (G,2,2)。 依合約送各自 Bearer，落子三元組依序為 gameId、turnNumber、columnNumber，body 另含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：409 GAME_PAUSED，不新增棋步，仍 in_progress
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：已滿 5 秒仍保存第二手。
- **需求依據**：FR-009、US2-2
- **斷言來源**：FR-009、US2-2；OpenAPI playMove；[原選案](selected.md)。

#### C65 小華於 4.999999 秒送第 2 手第 2 欄（B08）

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；首讀 OnlineRoomStore.moves(gameId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。原席位小明、小華，已開局，小明先下第 1 欄，輪到小華；小明未滿 5 秒，小華仍在線且是當前玩家。
- **輸入**：小明距最後確認 4.999999 秒；在線當前玩家小華送 (G,2,2)。 依合約送各自 Bearer，落子三元組依序為 gameId、turnNumber、columnNumber，body 另含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：可落子，第 2 手保存且回合回到小明
- **必須不變**：原局 ID 與先手；任何原已確認前綴棋步及原格位不變。
- **預期 Red**：未滿 5 秒而遭 GAME_PAUSED。
- **需求依據**：FR-005、FR-009
- **斷言來源**：FR-005、FR-009；OpenAPI playMove；DBML D3；[原選案](selected.md)。

#### C67 小明用原憑證同步（B09）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。原席位小明、小華，已開局，小明先下第 1 欄，輪到小華；小明離線 29.999999 秒，小華仍在線。
- **輸入**：小明用原憑證同步 依合約送各自 Bearer，sync 無 body。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：原房、原席和同一局，第 1 手與輪到小華維持，可恢復
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 非本次同步的原席最後在線不變。
- **預期 Red**：門檻前合法返回被當成過期。
- **需求依據**：FR-010、FR-011、FR-015、US2-3
- **斷言來源**：FR-010、FR-011、FR-015、US2-3；OpenAPI syncRoom；[原選案](selected.md)。

#### C68 小美試同步和加入原房（B09）

- **類型**：TDD Slice
- **介面／seam**：B1、B3／POST /api/online/rooms/{roomId}/sync；POST /api/online/rooms/join
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。原席位小明、小華，已開局，小明先下第 1 欄，輪到小華；小明離線，小美持房碼和自己的憑證。
- **輸入**：小美用自己的 Bearer POST /{R}/sync（無 body），再以 code=K、nickname=小美和新 ID 請求加入。 依合約送各自 Bearer，join：operationId、code=該房 K、nickname=具名訪客；sync 無 body。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：同步 ROOM_FORBIDDEN；加入被拒，不能取得小明的席位或盤面
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：房外憑證讀到原席與棋盤。
- **需求依據**：FR-011、FR-016、US2-3
- **斷言來源**：FR-011、FR-016、US2-3；OpenAPI syncRoom／joinRoom；[原選案](selected.md)。

#### C69 小明先以原憑證同步（B09）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。原席位小明、小華，已開局，小明先下第 1 欄，輪到小華；小明距 t0 恰 30 秒，小華剛在線。
- **輸入**：小明先以原憑證同步，再重送同步，最後由小華讀取 依合約送各自 Bearer，sync 無 body。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：小明看 timeout 及小華勝、canAct=false；重試不續期或改裁定
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：原到期席可操作或其時間更新。
- **需求依據**：FR-010、FR-015、US2-4
- **斷言來源**：FR-010、FR-015、US2-4；OpenAPI syncRoom；[原選案](selected.md)。

#### C70 於 t0+30 用到期的小明憑證同步（B09）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。原席位小明、小華，已開局，小明先下第 1 欄，輪到小華；t0 小明最後在線，小華 t0+10 秒最後在線。
- **輸入**：於 t0+30 用到期的小明憑證同步，然後於 t0+39 讓小華原身分返回 依合約送各自 Bearer，sync 無 body。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：先 paused、小明不可操作；再 timeout、小華勝，棋步維持
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。
- **預期 Red**：小華未返回便出現 timeout。
- **需求依據**：FR-010、US2-4
- **斷言來源**：FR-010、US2-4；OpenAPI syncRoom；[原選案](selected.md)。

#### C71 於 t0+30 用小明憑證同步（B09）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。原席位小明、小華，已開局，小明先下第 1 欄，輪到小華；t0 小明最後在線，小華 t0+10 秒最後在線。
- **輸入**：於 t0+30 用小明憑證同步；小華不回，至 t0+40 用原身分同步 依合約送各自 Bearer，sync 無 body。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：先 paused；兩席到期後 void 且無勝方，重複返回保持結果
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：雙席到期仍為 paused。
- **需求依據**：FR-010、FR-016、US2-4
- **斷言來源**：FR-010、FR-016、US2-4；OpenAPI syncRoom；[原選案](selected.md)。

#### C72 只由小華發起首次同步並在回應後讀保存（B09）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。原席位小明、小華，已開局，小明先下第 1 欄，輪到小華；兩席已離線，小明剛到 30 秒，小華距最後確認 20 秒。
- **輸入**：只由小華發起首次同步並在回應後讀保存 依合約送各自 Bearer，sync 無 body。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：小華返回後直接 timeout、小華勝，原棋步保持
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 非本次同步的原席最後在線不變。
- **預期 Red**：合法小華首次返回仍讀到 paused。
- **需求依據**：FR-010、US2-4
- **斷言來源**：FR-010、US2-4；OpenAPI syncRoom；[原選案](selected.md)。

#### C73 在 t0+29.999999 秒令小明同步（B10）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。原席位小明、小華，已開局，小明先下第 1 欄，輪到小華；同一隔離資料庫重啟 HTTP，小明原憑證仍有效。
- **輸入**：小華最後在線 t0+29 秒。以同庫重啟後，小明在 t0+29.999999 秒及 t0+30 秒各於獨立房原身分同步。後一分支須見 timeout、小華勝。 依合約送各自 Bearer，sync 無 body。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：界線前保留原席原盤與小華回合；達界線按原 t0 裁定 timeout、小華勝、canAct=false，小明時間仍 t0。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。
- **預期 Red**：重啟後恰滿 30 秒仍可操作。
- **需求依據**：FR-010、FR-011、FR-015、US2-3、SC-004
- **斷言來源**：FR-010、FR-011、FR-015、US2-3、SC-004；OpenAPI syncRoom；research.md §3–4；[原選案](selected.md)。

#### C74 小華以原憑證同步（B10）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「七手盤」。小明七手直連四已終局，已切換到同庫重啟。
- **輸入**：小華以原憑證同步 依合約送各自 Bearer，sync 無 body。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：原局、棋步、手數與小明勝保持
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。
- **預期 Red**：重啟後原連四勝者消失。
- **需求依據**：FR-011、FR-015
- **斷言來源**：FR-011、FR-015；OpenAPI syncRoom；[原選案](selected.md)。

#### C89 小明以原身分送合法第 2 手第 2 欄（U2落子x）

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。小明 t0 最後在線且現在 t0+30；小華最後在線 t0+29；只下第 1 手且輪到小明；由另一原席先手落第 1 欄。
- **輸入**：小明以原身分送新 ID 的 (G,2,2)。 依合約送各自 Bearer，落子三元組依序為 gameId、turnNumber、columnNumber，body 另含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：到期者 403 RECONNECT_EXPIRED；保存 timeout、小華勝，原棋步不變，未離開的席位最後在線時間不變
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：首讀得到 in_progress 或不同的勝方。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI playMove；[原選案](selected.md)。

#### C94 小明以原身分主動離房（U2離開x）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。小明 t0 最後在線且現在 t0+30；小華最後在線 t0+29；只下第 1 手，原盤未終局。
- **輸入**：小明以原身分與新 ID 提交離房。 依合約送各自 Bearer，leave：body 含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：到期者 403 RECONNECT_EXPIRED；保存 timeout、小華勝，原棋步不變，未離開的席位最後在線時間不變
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：首讀得到 in_progress 或不同的勝方。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI leaveRoom；[原選案](selected.md)。

#### C99 小明以原身分發起首次同步（U2同步x）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。小明 t0 最後在線且現在 t0+30；小華最後在線 t0+29；只下第 1 手，原盤未終局。
- **輸入**：小明以原身分在指定時刻發起首次同步。 依合約送各自 Bearer，sync 無 body。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：回應可讀，canAct=false，原確認時間不變；保存 timeout、小華勝，原棋步不變
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：首讀得到 in_progress 或不同的勝方。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI syncRoom；[原選案](selected.md)。

#### C107 小華以原身分送合法第 2 手第 2 欄（U2落子o）

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。小明 t0 最後在線且現在 t0+30；小華最後在線 t0+29；只下第 1 手且輪到小華；由另一原席先手落第 1 欄。
- **輸入**：小華以原身分送新 ID 的 (G,2,2)。 依合約送各自 Bearer，落子三元組依序為 gameId、turnNumber、columnNumber，body 另含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：409 GAME_FINISHED；保存 timeout、小華勝，原棋步不變，未離開的席位最後在線時間不變
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：首讀得到 in_progress 或不同的勝方。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI playMove；[原選案](selected.md)。

#### C112 小華以原身分主動離房（U2離開o）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。小明 t0 最後在線且現在 t0+30；小華最後在線 t0+29；只下第 1 手，原盤未終局。
- **輸入**：小華以原身分與新 ID 提交離房。 依合約送各自 Bearer，leave：body 含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：合資格離房成功且保留已達成的 timeout；保存 timeout、小華勝，原棋步不變，未離開的席位最後在線時間不變 成功狀態依比對方式；以原回應或公開讀值判定。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 仍具有效席位的成員最後在線不變。
- **預期 Red**：首讀得到 in_progress 或不同的勝方。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI leaveRoom；[原選案](selected.md)。

#### C117 小華以原身分發起首次同步（U2同步o）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。小明 t0 最後在線且現在 t0+30；小華最後在線 t0+29；只下第 1 手，原盤未終局。
- **輸入**：小華以原身分在指定時刻發起首次同步。 依合約送各自 Bearer，sync 無 body。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：回傳新快照；到期席時間不變，僅未到期的訪客可更新；保存 timeout、小華勝，原棋步不變
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 非本次同步的原席最後在線不變。
- **預期 Red**：首讀得到 in_progress 或不同的勝方。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI syncRoom；[原選案](selected.md)。

#### C125 小明以原身分送合法第 2 手第 2 欄（U2落子w）

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。小明 t0 最後在線且現在 t0+30；小華最後在線 t0+10；只下第 1 手且輪到小明；由另一原席先手落第 1 欄。
- **輸入**：小明以原身分送新 ID 的 (G,2,2)。 依合約送各自 Bearer，落子三元組依序為 gameId、turnNumber、columnNumber，body 另含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：到期者 403 RECONNECT_EXPIRED；保存 in_progress、繼續等候，原棋步不變，未離開的席位最後在線時間不變 只讀保存值可證 in_progress 及原棋步；房間 paused 需由公開回應觀察，唯讀 Store 不支持斷言其已提交。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：首讀出現新增的第 2 手。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI playMove；[原選案](selected.md)。

#### C131 小明以原身分主動離房（U2離開w）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。小明 t0 最後在線且現在 t0+30；小華最後在線 t0+10；只下第 1 手，原盤未終局。
- **輸入**：小明以原身分與新 ID 提交離房。 依合約送各自 Bearer，leave：body 含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：到期者 403 RECONNECT_EXPIRED；保存 in_progress、繼續等候，原棋步不變，未離開的席位最後在線時間不變 只讀保存值可證 in_progress 及原棋步；房間 paused 需由公開回應觀察，唯讀 Store 不支持斷言其已提交。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：已到期小明的原座被這次離房釋出。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI leaveRoom；[原選案](selected.md)。

#### C137 小明以原身分發起首次同步（U2同步w）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。小明 t0 最後在線且現在 t0+30；小華最後在線 t0+10；只下第 1 手，原盤未終局。
- **輸入**：小明以原身分在指定時刻發起首次同步。 依合約送各自 Bearer，sync 無 body。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：回應可讀，canAct=false，原確認時間不變；保存 in_progress、繼續等候，原棋步不變
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：已到期小明的最後在線從 t0 變為 t0+30 秒。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI syncRoom；[原選案](selected.md)。

#### C146 小華以原身分送合法第 2 手第 2 欄（U2落子a）

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。小明 t0 最後在線且現在 t0+30；小華最後在線 t0+10；只下第 1 手且輪到小華；由另一原席先手落第 1 欄。
- **輸入**：小華以原身分送新 ID 的 (G,2,2)。 依合約送各自 Bearer，落子三元組依序為 gameId、turnNumber、columnNumber，body 另含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：409 GAME_PAUSED；保存 in_progress、繼續等候，原棋步不變，未離開的席位最後在線時間不變 只讀保存值可證 in_progress 及原棋步；房間 paused 需由公開回應觀察，唯讀 Store 不支持斷言其已提交。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：首讀出現新增的第 2 手。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI playMove；[原選案](selected.md)。

#### C152 仍合資格的暫離玩家主動離開（U2離開a）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。小明 t0 最後在線且現在 t0+30；小華最後在線 t0+10；只下第 1 手，原盤未終局。
- **輸入**：小華以原身分與新 ID 提交離房。 依合約送各自 Bearer，leave：body 含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：合資格小華離房成功，釋出小華席位。當時尚未形成逾時勝局，應保存 resignation、小明勝。原棋步不變，小明最後確認仍為 t0。 成功狀態依比對方式；以原回應或公開讀值判定。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 仍具有效席位的成員最後在線不變。
- **預期 Red**：離房後首讀結果仍 in_progress 或勝方不是小明。
- **需求依據**：FR-010、FR-016、FR-008
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI leaveRoom；FR-008；OpenAPI leaveRoom 的暫停中合資格離開條款；[原選案](selected.md)。

#### C158 小華以原身分發起首次同步（U2同步a）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。小明 t0 最後在線且現在 t0+30；小華最後在線 t0+10；只下第 1 手，原盤未終局。
- **輸入**：小華以原身分在指定時刻發起首次同步。 依合約送各自 Bearer，sync 無 body。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：回傳新快照；到期席時間不變，僅未到期的訪客可更新；保存 timeout、小華勝，原棋步不變
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 非本次同步的原席最後在線不變。
- **預期 Red**：首讀得到 in_progress 或不同的勝方。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI syncRoom；[原選案](selected.md)。

#### C167 小明以原身分送合法第 2 手第 2 欄（U2落子v）

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。兩席最後在線同為 t0，現在 t0+30；只下第 1 手且輪到小明；由另一原席先手落第 1 欄。
- **輸入**：小明以原身分送新 ID 的 (G,2,2)。 依合約送各自 Bearer，落子三元組依序為 gameId、turnNumber、columnNumber，body 另含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：到期者 403 RECONNECT_EXPIRED；保存 void、無勝方，原棋步不變，未離開的席位最後在線時間不變
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：首讀得到勝方或仍為 in_progress。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI playMove；[原選案](selected.md)。

#### C172 小明以原身分主動離房（U2離開v）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。兩席最後在線同為 t0，現在 t0+30；只下第 1 手，原盤未終局。
- **輸入**：小明以原身分與新 ID 提交離房。 依合約送各自 Bearer，leave：body 含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：到期者 403 RECONNECT_EXPIRED；保存 void、無勝方，原棋步不變，未離開的席位最後在線時間不變
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：首讀得到勝方或仍為 in_progress。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI leaveRoom；[原選案](selected.md)。

#### C177 小明以原身分發起首次同步（U2同步v）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。兩席最後在線同為 t0，現在 t0+30；只下第 1 手，原盤未終局。
- **輸入**：小明以原身分在指定時刻發起首次同步。 依合約送各自 Bearer，sync 無 body。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：回應可讀，canAct=false，原確認時間不變；保存 void、無勝方，原棋步不變
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：首讀得到勝方或仍為 in_progress。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI syncRoom；[原選案](selected.md)。

#### C185 小明原憑證以原識別、原入參重送第 1 手（U2r）

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。小明的第 1 手已確認；小明正好到期，小華仍在線且輪到第 2 手。
- **輸入**：小明最後在線 t0、小華 t0+29 秒；t0+30 秒以原 Bearer、原 ID 重播 (G,1,1)。 依合約送各自 Bearer，落子三元組依序為 gameId、turnNumber、columnNumber，body 另含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：依總則保留原 HTTP／收據，棋步不重做；當前保存 timeout、小華勝，原時間不變
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：到期重播失去原成功收據或已存裁定仍未完成。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 7–11 行及 playMove；[原選案](selected.md)。

#### C188 小華送第 2 手第 2 欄（U2n）

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。原席位小明、小華，已開局，小明先下第 1 欄，輪到小華；小華最後在線 t0，小明在線，t0+29.999999 秒輪到小華但小華已暫離。
- **輸入**：小華距最後確認 t0+29.999999 秒、小明在線；小華用自己的憑證與新 ID 送 (G,2,2)。 依合約送各自 Bearer，落子三元組依序為 gameId、turnNumber、columnNumber，body 另含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：不構成返回，拒絕落子，兩席最後在線不變 確認原棋步順序及應保留的勝方。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：暫離者落子被當成返回而成功。
- **需求依據**：FR-009、FR-010
- **斷言來源**：FR-009、FR-010；OpenAPI playMove；DBML D3；[原選案](selected.md)。

#### C189 仍合資格的小華主動離開（U2n）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave；OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。原席位小明、小華，已開局，小明先下第 1 欄，輪到小華；小華最後在線 t0，小明在線，現在 t0+29.999999 秒。
- **輸入**：小華距最後確認 t0+29.999999 秒、小明在線；小華用原憑證及新 ID 離房。 依合約送各自 Bearer，leave：body 含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：resignation、小明勝；對手在線時間不變，離開席位釋出 成功狀態依比對方式；以原回應或公開讀值判定。 確認原棋步順序及應保留的勝方。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 仍具有效席位的成員最後在線不變。
- **預期 Red**：期限內離開未記為 resignation。
- **需求依據**：FR-008、FR-010
- **斷言來源**：FR-008、FR-010；OpenAPI leaveRoom；DBML D3；[原選案](selected.md)。

#### C190 兩席用原憑證同步（U2n）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync；OnlineRoomStore.savedGame(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。已裁定 timeout 或 void 且雙席都到期。
- **輸入**：已保存 timeout、小明勝及 void、無勝方，各用獨立房；兩席都到期後各以原身分同步，無 body。 依合約送各自 Bearer，sync 無 body。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：只見原結果，勝方不變且 canAct=false 確認原棋步順序及應保留的勝方。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：後到的過期同步改寫原勝方。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI syncRoom；[原選案](selected.md)。

#### C194 小明送第 7 手（R02）

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST /api/online/rooms/{roomId}/moves；POST /api/online/rooms/{roomId}/leave；首讀 OnlineRoomStore.savedGame(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「六手盤」。兩席均在線；欄 1、2 交錯六手，小明可下一手連四。
- **輸入**：小明送新 ID 的 (G,7,1)，小華送新 ID 離開。三個獨立六手盤分別重疊送出、先完成落子才離開、先完成離開才落子。 依合約送各自 Bearer，落子三元組依序為 gameId、turnNumber、columnNumber，body 另含 operationId；leave：body 含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：一個終局。落子先確定為 connect_four/7 手；離開先確定為 resignation/6 手，兩者勝方均小明 確認原棋步順序及應保留的勝方。
- **必須不變**：原局 ID 與先手；任何原已確認前綴棋步及原格位不變。
- **預期 Red**：第 7 手保存後終局被改成認輸。
- **需求依據**：FR-006、FR-008、FR-016
- **斷言來源**：FR-006、FR-008、FR-016；OpenAPI playMove／leaveRoom；DBML D1–D2；[原選案](selected.md)。

#### C195 各以不同操作識別重疊提交主動離開（R02）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave；首讀 OnlineRoomStore.savedGame(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。原席位小明、小華，已開局，小明先下第 1 欄，輪到小華；兩個原玩家在線。
- **輸入**：小明與小華各以原 Bearer 及不同新 ID，重疊送離房。 依合約送各自 Bearer，leave：body 含 operationId。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)。
- **預期輸出**：savedGame 只保有一個 resignation，原的 (1,1) 維持；勝方為已知先完成生效的離開者之對手。重疊分支在不能辨識實際先後時只接受原兩席之一為勝方，兩操作回應與可讀保存結果不得顯示不同已確定勝方。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 仍具有效席位的成員最後在線不變。
- **預期 Red**：兩個離開先後寫入不同勝方。
- **需求依據**：FR-008、FR-016
- **斷言來源**：FR-008、FR-016；OpenAPI leaveRoom；DBML D2；[原選案](selected.md)。

#### Acceptance Journey

#### J02 原頁重整、逾期勝利與作廢（C75）

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／UI O2–O3
- **意圖**：防止完整使用者流程失去共同確認的狀態。
- **前置條件**：一手盤。小明先手、兩頁原身分。三分支各重新開局。
- **輸入**：
  1. 小明確認第 1 手第 1 欄後隔離該頁，各分支控制最後在線起點；小華在可在線分支維持有效同步。
  2. 在可保持小華在線的分支，推進至小明最後在線滿 5 秒，由小華觀察。
  3. 第一分支在 t0+29.999999 秒恢復小明原頁連線並重整。
  4. 第二分支小明不返回，t0+30 秒小華仍在線。
  5. 第三分支兩席最後在線均為 t0，到 t0+30 秒才讓原頁讀結果。
- **觀測通道**：原分頁的畫面、座位、棋盤、訊息清單與按鈕。
- **預期輸出**：
  1. 兩頁已確認原一手盤，輪到小華。
  2. 小華見「等待重連」，原盤保留且各欄停用。雙席同時到期分支不在中途同步。
  3. 小明回原房原席原局，第 1 手不變，仍輪到小華。
  4. 小華看到自己因對手重連逾時而獲勝，盤面鎖定。
  5. 看到「對局作廢。雙方重連均已逾時」，盤面鎖定。
- **必須不變**：既有原房、原席、棋局及第 1 手，終局前原回合不漂移。
- **預期 Red**：期限內重整後失去原座；逾期頁仍可落子。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4
- **斷言來源**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4；OpenAPI syncRoom；UI O3、§4；[原選案](selected.md)。

#### 前端 TDD Slice

#### C76 小明點「離開房間」再確認「離開將判為認輸」（F04）

- **類型**：TDD Slice
- **介面／seam**：F3／四子棋畫面 F3
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。原席位小明、小華，已開局，小明先下第 1 欄，輪到小華。
- **輸入**：小明點「離開房間」再確認「離開將判為認輸」
- **觀測通道**：可見畫面、文字、棋盤格及控制項狀態。
- **預期輸出**：小華看到「小華獲勝。小明已認輸」且不能落子
- **必須不變**：對手畫面原已確認一手盤。
- **預期 Red**：確認離房後對手仍可操作棋盤。
- **需求依據**：FR-008、US2-1
- **斷言來源**：FR-008、US2-1；UI O3、§4；[原選案](selected.md)。

### US3

#### 資料庫 TDD Slice

#### C77 小明送「先來」（D07）

- **類型**：TDD Slice
- **介面／seam**：D4／B4／POST /api/online/rooms/{roomId}/messages；GET /api/online/rooms/{roomId}/messages
- **意圖**：防止服務重啟丟失已確認訊息順序。
- **前置條件**：Fixture「一手盤」。雙席在線且已開局。
- **輸入**：小明送「先來」、小華送「換你」；重播第一筆，驗原收據，並以同庫重啟後用原身分 GET。 依合約送各自 Bearer，POST body 包含 operationId、messageText。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)、有會籍的原席 GET /api/online/rooms/{R}/messages。
- **預期輸出**：兩條原文含暱稱，序號 1、2，原則重播不新增，重啟後順序一致 成功狀態依比對方式；以原回應或公開讀值判定。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。
- **預期 Red**：重啟後缺一筆訊息或次序翻轉。
- **需求依據**：FR-012、FR-015、FR-016、SC-004
- **斷言來源**：FR-012、FR-015、FR-016、SC-004；OpenAPI sendMessage／listMessages；DBML D4；[原選案](selected.md)。

#### 後端 TDD Slice

#### C78 小明送「<b>將軍</b>」（B20）

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages；GET /api/online/rooms/{roomId}/messages；OnlineRoomStore.savedGame(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。原席位小明、小華，已開局，小明先下第 1 欄，輪到小華。
- **輸入**：小明送 `<b>將軍</b>`、小華送「換你」，各用自己憑證及新 ID。兩人分別 GET。 依合約送各自 Bearer，POST body 包含 operationId、messageText。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)、有會籍的原席 GET /api/online/rooms/{R}/messages。
- **預期輸出**：文字原樣、兩人同序與正確暱稱，棋步與回合維持 成功狀態依比對方式；以原回應或公開讀值判定。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：讀回「將軍」但少了原標記。
- **需求依據**：FR-012、FR-014、US3-1、US3-3
- **斷言來源**：FR-012、FR-014、US3-1、US3-3；OpenAPI sendMessage／listMessages；[原選案](selected.md)。

#### C79 分別讀取和送「你好」（B20）

- **類型**：TDD Slice
- **介面／seam**：B4／GET /api/online/rooms/{roomId}/messages；POST /api/online/rooms/{roomId}/messages
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「只有首則訊息」。已有一則，房外小美只持房碼與自己的憑證。
- **輸入**：小美持自己的房外憑證 GET，再以新 ID POST「你好」。 依合約送各自 Bearer，POST body 包含 operationId、messageText。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.members(R)、有會籍的原席 GET /api/online/rooms/{R}/messages。
- **預期輸出**：均 403 ROOM_FORBIDDEN，回應不揭露訊息，成員首讀仍原清單
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。 所有既有訊息的序號、暱稱與原文不變。
- **預期 Red**：小美讀到第一筆房內訊息。
- **需求依據**：FR-013、FR-016、US3-2、SC-005
- **斷言來源**：FR-013、FR-016、US3-2、SC-005；OpenAPI sendMessage／listMessages；[原選案](selected.md)。

#### C80 小華在獨立測試房送 兩個空格（B21a）

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages；GET /api/online/rooms/{roomId}/messages
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「只有首則訊息」。原席小華，已存一則；對局席位在線。
- **輸入**：小華送兩個 U+0020。 依合約送各自 Bearer，POST body 包含 operationId、messageText。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.members(R)、有會籍的原席 GET /api/online/rooms/{R}/messages。
- **預期輸出**：純空白：400 MESSAGE_BLANK，既有訊息維持
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。 所有既有訊息的序號、暱稱與原文不變。
- **預期 Red**：兩個空格新增到清單。
- **需求依據**：FR-013、US3-2
- **斷言來源**：FR-013、US3-2；spec Assumptions；OpenAPI sendMessage；[原選案](selected.md)。

#### C81 小華在獨立測試房送 一個「好」（B21b）

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages；GET /api/online/rooms/{roomId}/messages
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「只有首則訊息」。原席小華，已存一則；對局席位在線。
- **輸入**：小華送一個「好」。 依合約送各自 Bearer，POST body 包含 operationId、messageText。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.members(R)、有會籍的原席 GET /api/online/rooms/{R}/messages。
- **預期輸出**：下限：接受且新增一筆 成功狀態依比對方式；以原回應或公開讀值判定。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。 所有既有訊息的序號、暱稱與原文不變。
- **預期 Red**：一個碼位被判空白。
- **需求依據**：FR-013、US3-2
- **斷言來源**：FR-013、US3-2；spec Assumptions；OpenAPI sendMessage；[原選案](selected.md)。

#### C82 小華在獨立測試房送 99 個 😀（B21b）

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages；GET /api/online/rooms/{roomId}/messages
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「只有首則訊息」。原席小華，已存一則；對局席位在線。
- **輸入**：小華送連續 99 個 😀。 依合約送各自 Bearer，POST body 包含 operationId、messageText。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.members(R)、有會籍的原席 GET /api/online/rooms/{R}/messages。
- **預期輸出**：上限內：接受且新增一筆 成功狀態依比對方式；以原回應或公開讀值判定。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。 所有既有訊息的序號、暱稱與原文不變。
- **預期 Red**：99 個 😀 被超限拒絕。
- **需求依據**：FR-013、US3-2
- **斷言來源**：FR-013、US3-2；spec Assumptions；OpenAPI sendMessage；[原選案](selected.md)。

#### C83 小華在獨立測試房送 100 個 😀（B21b）

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages；GET /api/online/rooms/{roomId}/messages
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「只有首則訊息」。原席小華，已存一則；對局席位在線。
- **輸入**：小華送連續 100 個 😀。 依合約送各自 Bearer，POST body 包含 operationId、messageText。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.members(R)、有會籍的原席 GET /api/online/rooms/{R}/messages。
- **預期輸出**：等於上限：接受且新增一筆，保留原碼位 成功狀態依比對方式；以原回應或公開讀值判定。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。 所有既有訊息的序號、暱稱與原文不變。
- **預期 Red**：100 個 😀 被超限拒絕。
- **需求依據**：FR-013、US3-2
- **斷言來源**：FR-013、US3-2；spec Assumptions；OpenAPI sendMessage；[原選案](selected.md)。

#### C84 小華在獨立測試房送 101 個「好」（B21c）

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages；GET /api/online/rooms/{roomId}/messages
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「只有首則訊息」。原席小華，已存一則；對局席位在線。
- **輸入**：小華送連續 101 個「好」。 依合約送各自 Bearer，POST body 包含 operationId、messageText。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.members(R)、有會籍的原席 GET /api/online/rooms/{R}/messages。
- **預期輸出**：越界：400 MESSAGE_TOO_LONG，既有訊息維持
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。 所有既有訊息的序號、暱稱與原文不變。
- **預期 Red**：101 字仍增加一筆。
- **需求依據**：FR-013、US3-2
- **斷言來源**：FR-013、US3-2；spec Assumptions；OpenAPI sendMessage；[原選案](selected.md)。

#### C85 併發兩席各送一則（B20）

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages；GET /api/online/rooms/{roomId}/messages
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「雙席空盤」。同房原席小明、小華；無舊訊息。
- **輸入**：小明「先來」與小華「換你」重疊送出，同時重送小明原 ID；兩種操作提交完畢後，小明以新 ID 再發「先來」。 依合約送各自 Bearer，POST body 包含 operationId、messageText。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.members(R)、有會籍的原席 GET /api/online/rooms/{R}/messages。
- **預期輸出**：頭兩個不同操作的序號唯一且一致排序；重送同收據；新 ID 同文成新的一筆 成功狀態依比對方式；以原回應或公開讀值判定。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。 所有既有訊息的序號、暱稱與原文不變。
- **預期 Red**：同一 ID 重送分配第二個序號。
- **需求依據**：FR-012、FR-016
- **斷言來源**：FR-012、FR-016；OpenAPI sendMessage／listMessages；DBML D4；[原選案](selected.md)。

#### C86 小明分別送「你好」並重讀（B20）

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages；GET /api/online/rooms/{roomId}/messages
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「雙席等候房」。分別從等候房及已終局同房各取有權原席。
- **輸入**：等候房與已終局房分別由仍具會籍的小明用新 ID 送「你好」並 GET。 依合約送各自 Bearer，POST body 包含 operationId、messageText。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)、有會籍的原席 GET /api/online/rooms/{R}/messages。
- **預期輸出**：均可讀寫，既確認結果沒有被聊天覆蓋 成功狀態依比對方式；以原回應或公開讀值判定。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：有會籍的終局席送訊息被拒。
- **需求依據**：FR-012、FR-015
- **斷言來源**：FR-012、FR-015；spec Assumptions；OpenAPI sendMessage／listMessages；[原選案](selected.md)。

#### C104 小明以原身分送「換你」（U3訊息x）

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId) + GET /api/online/rooms/{roomId}/messages
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「只有首則訊息」。小明 t0 最後在線且現在 t0+30；小華最後在線 t0+29；只下第 1 手且已有一筆「先來」。
- **輸入**：小明以原身分與新操作 ID 發送「換你」。 依合約送各自 Bearer，POST body 包含 operationId、messageText。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)、有會籍的原席 GET /api/online/rooms/{R}/messages。
- **預期輸出**：403 RECONNECT_EXPIRED，清單原樣；保存 timeout、小華勝，原棋步不變，未離開的席位最後在線時間不變
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。 所有既有訊息的序號、暱稱與原文不變。
- **預期 Red**：首讀得到 in_progress 或不同的勝方。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI sendMessage；[原選案](selected.md)。

#### C122 小華以原身分送「換你」（U3訊息o）

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId) + GET /api/online/rooms/{roomId}/messages
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「只有首則訊息」。小明 t0 最後在線且現在 t0+30；小華最後在線 t0+29；只下第 1 手且已有一筆「先來」。
- **輸入**：小華以原身分與新操作 ID 發送「換你」。 依合約送各自 Bearer，POST body 包含 operationId、messageText。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)、有會籍的原席 GET /api/online/rooms/{R}/messages。
- **預期輸出**：合資格原席訊息新增一筆，最後在線時間不變；保存 timeout、小華勝，原棋步不變，未離開的席位最後在線時間不變 成功狀態依比對方式；以原回應或公開讀值判定。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。 所有既有訊息的序號、暱稱與原文不變。
- **預期 Red**：首讀得到 in_progress 或不同的勝方。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI sendMessage；[原選案](selected.md)。

#### C142 小明以原身分送「換你」（U3訊息w）

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId) + GET /api/online/rooms/{roomId}/messages
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「只有首則訊息」。小明 t0 最後在線且現在 t0+30；小華最後在線 t0+10；只下第 1 手且已有一筆「先來」。
- **輸入**：小明以原身分與新操作 ID 發送「換你」。 依合約送各自 Bearer，POST body 包含 operationId、messageText。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)、有會籍的原席 GET /api/online/rooms/{R}/messages。
- **預期輸出**：403 RECONNECT_EXPIRED，清單原樣；保存 in_progress、繼續等候，原棋步不變，未離開的席位最後在線時間不變 只讀保存值可證 in_progress 及原棋步；房間 paused 需由公開回應觀察，唯讀 Store 不支持斷言其已提交。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。 所有既有訊息的序號、暱稱與原文不變。
- **預期 Red**：同一前提下清單新增數量或最後在線時間與預期不符。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI sendMessage；[原選案](selected.md)。

#### C163 小華以原身分送「換你」（U3訊息a）

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId) + GET /api/online/rooms/{roomId}/messages
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「只有首則訊息」。小明 t0 最後在線且現在 t0+30；小華最後在線 t0+10；只下第 1 手且已有一筆「先來」。
- **輸入**：小華以原身分與新操作 ID 發送「換你」。 依合約送各自 Bearer，POST body 包含 operationId、messageText。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)、有會籍的原席 GET /api/online/rooms/{R}/messages。
- **預期輸出**：合資格原席訊息新增一筆，最後在線時間不變；保存 in_progress、繼續等候，原棋步不變，未離開的席位最後在線時間不變 成功狀態依比對方式；以原回應或公開讀值判定。 只讀保存值可證 in_progress 及原棋步；房間 paused 需由公開回應觀察，唯讀 Store 不支持斷言其已提交。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。 所有既有訊息的序號、暱稱與原文不變。
- **預期 Red**：同一前提下清單新增數量或最後在線時間與預期不符。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI sendMessage；[原選案](selected.md)。

#### C182 小明以原身分送「換你」（U3訊息v）

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages；首讀 OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId) + GET /api/online/rooms/{roomId}/messages
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「只有首則訊息」。兩席最後在線同為 t0，現在 t0+30；只下第 1 手且已有一筆「先來」。
- **輸入**：小明以原身分與新操作 ID 發送「換你」。 依合約送各自 Bearer，POST body 包含 operationId、messageText。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)、有會籍的原席 GET /api/online/rooms/{R}/messages。
- **預期輸出**：403 RECONNECT_EXPIRED，清單原樣；保存 void、無勝方，原棋步不變，未離開的席位最後在線時間不變
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。 所有既有訊息的序號、暱稱與原文不變。
- **預期 Red**：首讀得到勝方或仍為 in_progress。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI sendMessage；[原選案](selected.md)。

#### C187 小明以同一憑證、識別及原文重送（U3r）

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages；首讀 GET /api/online/rooms/{roomId}/messages + OnlineRoomStore.savedGame(roomId) + OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「只有首則訊息」。小明曾以一個操作識別送「先來」成功；至 t0+30 小明未續期、小華在線。
- **輸入**：小明最後在線 t0、小華 t0+29 秒；t0+30 秒小明以原 Bearer 與原 ID 重送「先來」。 依合約送各自 Bearer，POST body 包含 operationId、messageText。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)、有會籍的原席 GET /api/online/rooms/{R}/messages。
- **預期輸出**：保留原 HTTP／訊息收據且清單只有原一則；保存 timeout、小華勝，兩席時間不因聊天變動 成功狀態依比對方式；以原回應或公開讀值判定。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。 所有既有訊息的序號、暱稱與原文不變。
- **預期 Red**：到期重播產生第二筆訊息。
- **需求依據**：FR-010、FR-016
- **斷言來源**：FR-010、FR-016；OpenAPI 總則第 7–11 行及 sendMessage；[原選案](selected.md)。

#### C191 小華以新操作識別送「換你」（U3n）

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages；OnlineRoomStore.members(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「一手盤」。原席位小明、小華，已開局，小明先下第 1 欄，輪到小華；小華於 t0 最後在線，小明在線，現在 t0+29.999999 秒。
- **輸入**：小華最後在線 t0、小明 t0+29 秒；於 t0+29.999999 秒小華以新 ID 發「換你」。 依合約送各自 Bearer，POST body 包含 operationId、messageText。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)、有會籍的原席 GET /api/online/rooms/{R}/messages。
- **預期輸出**：訊息新增，未更新兩席最後在線，未改棋步與回合 成功狀態依比對方式；以原回應或公開讀值判定。
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。
- **預期 Red**：發訊息使小華在線時間更新。
- **需求依據**：FR-010、FR-012
- **斷言來源**：FR-010、FR-012；OpenAPI sendMessage；DBML D3–D4；[原選案](selected.md)。

#### C192 只執行 GET（U3n）

- **類型**：TDD Slice
- **介面／seam**：B4／GET /api/online/rooms/{roomId}/messages；OnlineRoomStore.members(roomId) + OnlineRoomStore.savedGame(roomId)
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「只有首則訊息」。已有「先來」，讀者原席仍有會籍；對局跨到期門檻但尚未處理。
- **輸入**：跨到期門檻後只有具會籍的原席執行一次 GET；以 Store 唯讀比較前後。
- **觀測通道**：命令回應／公開回傳。 回應後先讀 OnlineRoomStore.savedGame(R) 與有局時的 moves(G)、OnlineRoomStore.members(R)、有會籍的原席 GET /api/online/rooms/{R}/messages。
- **預期輸出**：依會籍只取訊息；最後在線、棋步及已存結果無變更
- **必須不變**：原棋局 ID、先手及已確認有序棋步；以相同棋步重建同一盤面。 依原會籍維持可讀的原席最後在線時間。 所有既有訊息的序號、暱稱與原文不變。
- **預期 Red**：唯讀 GET 導致已存結果從 in_progress 變成 timeout。
- **需求依據**：FR-010、FR-012
- **斷言來源**：FR-010、FR-012；OpenAPI listMessages；DBML D3–D4；[原選案](selected.md)。

#### Acceptance Journey

#### J03 同房訊息、重整與房外限制（C87）

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／UI O4 與 O3
- **意圖**：防止完整使用者流程失去共同確認的狀態。
- **前置條件**：一手盤，小明先手；小明、小華、小美各用獨立頁面。
- **輸入**：
  1. 小明傳送 `<b>將軍</b>`。
  2. 小華傳送「換你」。
  3. 小華重整原分頁。
  4. 小美僅持房碼，以自己的分頁試圖讀寫同房聊天。
- **觀測通道**：原分頁的畫面、座位、棋盤、訊息清單與按鈕。
- **預期輸出**：
  1. 兩房內頁均顯示小明與原樣字串 `<b>將軍</b>`，DOM 為純文字。
  2. 兩房內頁順序均為小明「<b>將軍</b>」、小華「換你」。
  3. 同一原席，兩則原文和暱稱順序維持，仍是相同一手盤與小華回合。
  4. 顯示「僅房內玩家可讀取或傳送訊息」，呈現零則房內訊息。
- **必須不變**：房間、原座、棋盤及小華回合；已確認訊息順序。
- **預期 Red**：重整後缺訊息或房外頁可讀第一則。
- **需求依據**：FR-011、FR-012、FR-013、FR-014、FR-015、US3-1、US3-2、US3-3、SC-005
- **斷言來源**：FR-011、FR-012、FR-013、FR-014、FR-015、US3-1、US3-2、US3-3、SC-005；UI O4、§4–5；[原選案](selected.md)。

#### 前端 TDD Slice

#### C88 分別輸入兩個空格及 101 個「好」並送出（F05）

- **類型**：TDD Slice
- **介面／seam**：F4／四子棋畫面 F4
- **意圖**：防止出現下列可從公開邊界觀察的錯誤。
- **前置條件**：Fixture「只有首則訊息」。房內畫面已顯示一則。
- **輸入**：分別輸入兩個空格及 101 個「好」並送出
- **觀測通道**：可見畫面、文字、棋盤格及控制項狀態。
- **預期輸出**：顯示「請輸入訊息」或「訊息最多 100 字」，草稿與原清單保持
- **必須不變**：原「先來」仍在相同位置，草稿與輸入原樣相同。
- **預期 Red**：顯示驗證錯誤時草稿已被清空。
- **需求依據**：FR-013、US3-2
- **斷言來源**：FR-013、US3-2；UI §5；[原選案](selected.md)。

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | --- | --- | --- | --- |
| NFR-001 | 本機雙前景頁從落子已確認至對手顯示新棋步及回合不超過 2 秒 | 真雙頁旅程，以第 1 手成功回應與對手同時看見棋子及新回合的時間差直接斷言 ≤ 2 秒 | J01（C41） | 單次端到端門檻即可斷言 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| --- | --- | --- |
| FR-001 | US1 | C01、C05、J01 |
| FR-002 | US1 | C02、C06、C07、C09、C46 |
| FR-003 | US1 | C10、C12、C13、J01 |
| FR-004 | US1 | C18、J01、C42、C43 |
| FR-005 | US1、US2 | C16、C18、C19、C20、C21、C22、C23、C24、C25、C26、C27、C43、C65 |
| FR-006 | US1、US2 | C28、C30、C32、C34、C36、C38、J01、C194 |
| FR-007 | US1 | C14、C15、C46 |
| FR-008 | US2 | C153、C56、C58、C60、C62、C152、C189、C194、C195、C76 |
| FR-009 | US2 | C47、C49、C50、C51、C52、C53、C66、C64、C65、C188、J02 |
| FR-010 | US2、US3 | C47、C48、C49、C50、C51、C52、C53、C90、C95、C100、C108、C113、C118、C126、C132、C138、C147、C153、C159、C168、C173、C178、C186、C56、C58、C60、C62、C67、C69、C70、C71、C72、C73、C89、C94、C99、C107、C112、C117、C125、C131、C137、C146、C152、C158、C167、C172、C177、C185、C188、C189、C190、J02、C104、C122、C142、C163、C182、C187、C191、C192 |
| FR-011 | US2、US3 | C48、C67、C68、C73、C74、J02、J03 |
| FR-012 | US3 | C77、C78、C85、C86、C191、C192、J03 |
| FR-013 | US3 | C79、C80、C81、C82、C83、C84、J03、C88 |
| FR-014 | US3 | C78、J03 |
| FR-015 | US1、US2、US3 | C01、C10、C16、C05、C28、C30、C32、C34、C36、C38、C49、C50、C51、C52、C53、C56、C58、C60、C62、C67、C69、C73、C74、J02、C77、C86、J03 |
| FR-016 | US1、US2、US3 | C01、C02、C10、C14、C16、C05、C07、C08、C09、C12、C13、C15、C19、C20、C21、C22、C23、C24、C25、C26、C27、C28、C30、C32、C34、C36、C38、C43、C49、C50、C51、C52、C53、C90、C95、C100、C108、C113、C118、C126、C132、C138、C147、C153、C159、C168、C173、C178、C186、C56、C58、C60、C62、C68、C71、C89、C94、C99、C107、C112、C117、C125、C131、C137、C146、C152、C158、C167、C172、C177、C185、C190、C194、C195、C77、C79、C85、C104、C122、C142、C163、C182、C187 |
| FR-017 | US1 | C44 |
| FR-018 | US1 | C45 |
| NFR-001 | US1 | J01 |
| SC-001 | US1 | J01 |
| SC-002 | US1 | J01 |
| SC-003 | US1 | C16、C27 |
| SC-004 | US2、US3 | C73、C77 |
| SC-005 | US3 | C79、J03 |
| US1-1 | US1 | C05、J01 |
| US1-2 | US1 | C06、C46 |
| US1-3 | US1 | C12、J01 |
| US1-4 | US1 | C18、J01、C42 |
| US1-5 | US1 | C19、C20、C21、C22、C23、C24、C25、C26 |
| US1-6 | US1 | C28、C30、C32、C34、C36、C38、J01 |
| US1-7 | US1 | C15 |
| US1-8 | US1 | C44、C45 |
| US2-1 | US2 | C56、C58、C60、C62、C76 |
| US2-2 | US2 | C64、J02 |
| US2-3 | US2 | C67、C68、C73、J02 |
| US2-4 | US2 | C69、C70、C71、C72、J02 |
| US3-1 | US3 | C78、J03 |
| US3-2 | US3 | C79、C80、C81、C82、C83、C84、J03、C88 |
| US3-3 | US3 | C78、J03 |

前端與雙頁組直接驗 FR-017、FR-018、NFR-001、SC-002；後端無可見模式、計時終點與樣式觀測。後端與資料組直接驗 SC-003 的同一操作實際併發與單步提交，畫面只驗使用路徑和可用狀態。SC-004 由 C73 的原房、原席、原盤及 C77 的訊息順序跨重啟組成，J02、J03 各驗原頁可見的續局或聊天恢復。

## 風險與未涵蓋

- 固定選案 C152／C153 同列「保留已達成的 timeout」和「resignation、小明勝」。在小華最後確認距今 20 秒且未同步返回的前提，FR-010 規定等待，尚無 timeout；FR-008 與 leaveRoom 允許該合資格席主動認輸。因此斷言 resignation、小明勝。原選案案例、操作者、時點與去向維持。
- [研究 §3–4](project/specs/001-connect-four-online/research.md) 的公開環境提供獨立容器、同庫 HTTP 重啟及時鐘接線，正式 online 排程可能寫入同房。在 C69–C74、HTTP 截止點與重播案（C89–C187 的入選 HTTP 案）應保留合約回應、實際授權與首讀保存斷言。歸因命令或排程須有隔離排程或可辨認寫入者的證據。依選案保留 Store 對照；C104、C122、C142、C163、C182、C187 的 B4 無等價獨立公開命令。C192 也須能排除排程剛好在 GET 前後寫入，才能把保存差異可靠歸給 GET。
- 額外 sync 和定時評估可以補做裁定，不能充當其他命令的第一個觀測。既有 service 宣告有 authorization，但缺少可隔離接線的證據。領域方法能驗記憶體結果；addMember、createGame、addMove 能驗低階保存，這些入口無法替代包含資格、同操作收據及提交的業務命令。完整候選與個別限制見[固定選案](selected.md#選案)。
- C49、C51、C66 及到期待命分支可觀察棋步、在線時間及尚未終局；目前沒有可唯讀斷言房間已提交 paused 的公開入口。已主動釋座的時間亦無法從 members 讀回。相關快照只證明回傳的可見狀態。
- C194、C195 以公開回應和首讀判斷允許的終局。不推定重疊起跑的實際提交順序；判定寫入者或暫態翻轉需有可觀測提交順序。R01 部分失敗與交易回滾維持風險，公開能力尚無法穩定在指定提交點安排中斷。
- UI 晚到交付在接線可測後執行；現有來源未公布可直接呼叫的前端狀態匯出。C10 的抽籤第二結果、HTTP 業務時鐘的實際採用及排程啟用狀態須在測試環境接妥後查證。舊同機及人機較細的策略與規則缺少本目錄的產品斷言。
