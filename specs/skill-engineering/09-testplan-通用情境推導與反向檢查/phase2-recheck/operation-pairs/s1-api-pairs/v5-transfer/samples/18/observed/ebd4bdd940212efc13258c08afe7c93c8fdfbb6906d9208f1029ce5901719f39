# 四子棋線上雙人對戰測試規劃草稿

依 [固定選案](selected.md)、[產品規格](project/specs/001-connect-four-online/spec.md)、[系統分析](project/specs/001-connect-four-online/plan.md)、[技術研究](project/specs/001-connect-four-online/research.md)、[技術堆疊](project/specs/001-connect-four-online/techstack.md)及[專案限制](project/reference/constraints.md)規劃。下文以 API、DB、UI、研究分別指 [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml)、[DBML](project/specs/001-connect-four-online/data/data-model.dbml)、[畫面規劃](project/specs/001-connect-four-online/ui/plan.md)及技術研究。案例標題與資料列沿用候選編號；同一標題列多個候選時共用前提與觀測。

## 測試範疇

- 納入邀請准入、準備、行棋與同步、重連與裁定、持久化與重送、房內聊天，以及同機雙人、人機入口及線上棋盤操作。
- 不納入對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管與歷史清單。依規格 Out of Scope。原 AI 策略細節缺規格及可執行參考。交易中斷 C74、C75 的限制見文末。

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
|---|---|---|---|---|---|
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | UI §3 O1/O5、§4–5 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | UI §2、§3 O2、§4–5 | US1 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | UI §3 O3、§4–5 | US2 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | UI §3 O4、§4–5 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | API createRoom、joinRoom、markReady | US1 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | API playMove、GameSnapshot | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | API syncRoom、leaveRoom、總則 | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | API sendMessage、listMessages | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | DB d1_room_membership、API Receipt | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | DB d2_game、API GameSnapshot | US1、US2、US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | DB d3_presence、API syncRoom | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | DB d4_messages、API MessageList | US3 | 後端 |

| 測試組 | 介面 | 技術及命令 |
|---|---|---|
| 瀏覽器 | F1–F4 | Playwright Chromium，`npm --prefix connect-four/frontend run test:e2e`。F2 若出現已證實的公開前端入口，可用 `npm --prefix connect-four/frontend test` 補強，見研究 §4。 |
| 後端 | B1–B4、D1–D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL 8.4，`mvn -f connect-four/backend/pom.xml verify`，見研究 §3–4。 |

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
|---|---|---|---|
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 先確認房、席、棋局與同步。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 沿用已確認棋步，驗原分頁、原期限及重啟。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用原房、棋局及原身分恢復，聊天到期沿用時間與裁定前提。 |

## 環境與 Fixtures

- **資料庫**：每案或每資料列獨立 MySQL 8.4、空資料並套用遷移。同案重啟保留容器與資料。直接 Store 組僅連資料庫，全程不啟動 HTTP context。HTTP 組使用隔離服務，瀏覽器雙頁各自持有身分，測試服務 8194、5194。研究 §3–4、測試環境摘錄。
- **時間**：業務時鐘固定於 T0 = 2026-12-13T00:00:00Z，按案例推進，不靠睡眠。T+秒數均以 T0 計，5 與 30 秒含等於。無時間案例保持 T0。到期首次觀測前停送非目標請求、停用頁面自動同步。HTTP online 排程隔離待證，Store 組沒有該排程。
- **身分與先手**：A（小明）、B（小華）、C（小美）、D（小安）使用不同高熵分頁憑證。後端用可控先手指定 A，瀏覽器依成功快照的先手使用對應頁。房間 R、房碼 K、棋局 G、會員及顏色取各案成功回應。另房 R2 以獨立房回應取得。具體操作 UUID 使用 `00000000-0000-4000-8000-` 加 12 位十進位序號，依各案各角色發送順序從 1 編號。寫「同 ID」沿用該操作原 UUID。並行的新操作先分配不同 UUID。每手以有效身分與當前手數提交，除該案明列被改動的值。
- **直接命令參數**：在獨立資料庫以同樣暱稱、席位和欄序列建立 Store 前提。建房、入席的 UUID 和房碼由呼叫端先給定並沿用回傳；Store 原席以事先生成、32 位元組的不同 `tokenHash` 識別，例如 A、B 分別為位元組 01、02 各重複 32 次。各新請求的 32 位元組 `requestHash` 使用各自不同的位元組值，重送沿用原值。現有邊界最早在對應案例的介面可執行時使用。
- **併發與順序**：同時案在所有目標提交就緒後放行，全部回覆後才讀取。指定先後的案例以前一操作已回應或已提交為界。受控回應案例先捕獲實際同房或異房快照，依案例次序交付。
- **環境證據**：研究 §3–4、[Store 宣告及查詢摘錄](project/reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt)、[測試環境摘錄](project/reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java)。接線及時間控制須在實作可執行後確認。

| Fixture | 內容 | 建立方式 | 最早可用 |
|---|---|---|---|
| 小明等候房 | R、K、一席小明 | A 建房，暱稱小明 | US1 C01 後 |
| 小明小華雙席 | A、B 均未準備 | 小明等候房，B 以 K、暱稱小華加入 | US1 C02 後 |
| 雙席空盤 | A、B 已準備、G 空盤 | 雙席各送準備，後端先手 A | US1 C08 後 |
| 已確認一手 | 第 1 手 A 下欄 1，B 為當前玩家 | 雙席空盤，A 送第 1 手欄 1 | US1 C12 後 |
| 終局前一手 | 6 手，A 下一手可直連四 | 雙席空盤，欄序 1、2、1、2、1、2 | US1 C12 後 |
| 直連四終局 | 第 7 手 A 直連四 | 終局前一手，A 下欄 1 | US1 C12 後，由 C17 直接確認終態前提，C11 另驗瀏覽器 |
| Store 已確認一手 | 相同一手與原席時間 | 以 C76 的角色及資料，在 T0 用 registerRoom(R,碼,A,小明,A hash,新 ID,requestHash,T0)、joinRoom(碼,B,小華,B hash,新 ID,requestHash,T0)、兩席各 ready(R,原 hash,新 ID,requestHash,T0,先手來源 0) 建立實際開局。取得 G 後 A 用 play(R,A hash,新 ID,requestHash,G,1,1,T0) 完成第 1 手；需 A 行棋時 B 另用原身分落第 2 手欄 2。先以 C76 的唯讀入口確認前提 | US1 C76 後 |
| 已保存在線時差 | A 最後同步 T0，B 為 T+0、10 或 29 | 在已確認一手或指定兩手後，T0 分別確認兩席，需較新 B 時僅用 B 同步到指定時刻。T+10 或 T+29 的續期先確認 B 仍具資格。取證後停止同步。 | US2 C40 起由本案建立，之後重用 |
| 兩則已確認訊息 | 小明「你好」、小華「收到」，序號 1、2 | 已確認一手，A、B 依次 POST messages 並讀取結果 | US3 C64 後建立，C70 驗併發及重播 |

## 測試案例

### 比對方式

HTTP 下文短路徑均以 `/api/online/rooms` 為前綴，`/R` 代表代入已取得的 roomId，受保護請求帶該列操作者 Bearer。簡寫「落子 G/2/3」為 `{"operationId":本次ID,"gameId":G,"turnNumber":2,"columnNumber":3}`。準備、離開只送 operationId；同步無 body；發訊息送 operationId 及 messageText。錯誤碼採 HTTP 狀態與 Error.code 精確比對，message 應為非空繁體中文提示，房外錯誤回應整體不得帶房間、訊息、憑證或快照。「相同」逐欄深比對，忽略 JSON 物件鍵序，陣列按原順序；「恰好」指完整集合及筆數，未指定順序時忽略集合排列。「不變」與觸發前唯讀快照比較，已釋出的席位以有效成員清單的缺席確認。棋盤為六列七欄、頂列先；落點 rowNumber 由底往上，欄由 1 起算。盤面凍結含逐格、已確認手數與棋步順序；暫停或終局時仍須依各案判定回合欄位與結果。HTTP 拒絕後讀 R 的 `savedGame`、G 的 `moves`、R 的 `members`，以 Store 讀值判定保存；同第三方同步及重啟之前先完成這些讀取。原收據逐欄比對，當前 room 可更新。UI 引號文字引用 UI §4–5；按鈕未訂文字時依其可見角色及用途辨識。無明定拒絕型別的 Store 分支以未確認操作與回讀效果判定。

### US1 與朋友從建房玩到終局

| Seams | 介面 | 能抓到 | 抓不到 |
|---|---|---|---|
| Store `createRoom/addMember/createGame/addMove/members/savedGame/moves` | D1、D2 | 重讀會員及棋步漏寫、錯序 | 業務權限及 HTTP 回應 |
| POST 建房、加入、準備、落子、同步、離開 | B1、B2、B3 | 授權、錯誤格式、唯一操作與回傳快照 | 瀏覽器畫面及同步延遲 |
| 模式、等候、棋盤及實際雙頁回應 | F1、F2 | 顯示、鍵盤、版本次序及同步 | 交易排程與資料庫歸因 |
#### C76 房、席與棋步可重新讀取

- **類型**：TDD Slice
- **介面／seam**：D1、D2／公開 Store 寫入與讀取
- **意圖**：防止已提交的房內棋步無法重建。
- **前置條件**：環境「資料庫」「時間」「直接命令參數」。
- **輸入**：以呼叫端新生成的 R、G、A、B UUID 與房碼 STORE76，依序 createRoom(R,STORE76,A,小明,A hash,T0)、addMember(R,B,小華,YELLOW,B hash,T0)、createGame(R,G,A,T0)、addMove(G,1,1)、addMove(G,2,2)。另以同庫重建 Store。
- **觀測通道**：members(R)、savedGame(R)、moves(G)。
- **預期輸出**：成員恰為 A 與 B，暱稱、席位及 lastSeenAt 分別為小明、紅、T0 與小華、黃、T0。savedGame 的 id=G、firstMemberId=A、result=in_progress、winner=null。兩處棋步按序皆為 (G,1,1)、(G,2,2)。
- **必須不變**：重新建立讀取端前後，兩席及兩手一致。
- **預期 Red**：新 Store 的棋步清單空白，或第一手讀成欄 2。
- **需求依據**：FR-015；DB D1、D2；研究 §3。

#### C01 建房重送原收據

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST /
- **意圖**：防止建房重試分配第二間房。
- **前置條件**：環境「資料庫」「身分與先手」。
- **輸入**：A 送 nickname=小明，原 body 同 ID 再送一次。
- **觀測通道**：兩次回應及 members(R)。
- **預期輸出**：兩次 201，收據全等、指向 R 及 A。首次 room.status=waiting、game=null，K 非空，R 只有一席小明。
- **必須不變**：第一次確認的房碼、席位與收據。
- **預期 Red**：第二次 201 的 room.id 與首次不同。
- **需求依據**：FR-001、FR-015、FR-016、US1-1；API createRoom、Receipt；DB D1。

#### C02 加入重送原席

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST /join
- **意圖**：防止入房重試改派席位。
- **前置條件**：Fixture「小明等候房」。
- **輸入**：B 送 code=K、nickname=小華，同 ID 重送。
- **觀測通道**：兩次回應與 members(R)。
- **預期輸出**：兩次 201，receipt 全等且同指 R、B。該房恰有 A、B 兩席且顏色不同。
- **必須不變**：A 原席與首次成功的 B 原席。
- **預期 Red**：重送得到不同 memberId 或 409 ROOM_FULL。
- **需求依據**：FR-001、FR-002、FR-016、US1-1；API joinRoom；DB D1。

#### C03 等候房拒絕第三席

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST /join
- **意圖**：防止已滿等候房加出第三席。
- **前置條件**：Fixture「小明小華雙席」。
- **輸入**：C 送 code=K、nickname=小美。
- **觀測通道**：拒絕回應與 members(R)。
- **預期輸出**：409 ROOM_FULL 且顯示可理解原因。
- **必須不變**：原 A、B 及其準備值。
- **預期 Red**：201 或有效席位多於兩個。
- **需求依據**：FR-002、US1-2；API joinRoom、Error。

#### C04／C10 未配置與已關房碼

- **類型**：TDD Slice
- **介面／seam**：B1、B3／POST /join、/leave
- **意圖**：防止失效房碼建立新會籍。
- **前置條件**：環境「資料庫」的空庫；C10 使用「小明等候房」，由 A 單獨離開。
- **輸入**：C04：C 以 code=NO-SUCH-04、nickname=小美加入。C10：A POST /R/leave 後，C 以原 K、nickname=小美加入。
- **觀測通道**：各回應；C10 在 A 離開回應後查 members(R)，再於 C 加入拒絕後讀一次。
- **預期輸出**：兩列都為 404 ROOM_NOT_FOUND。C10 離開為 200，leave 收據指原房及原席，R 無有效席位。
- **必須不變**：C04 原空庫沒有會籍可比較；C10 加入前後有效席為空。
- **預期 Red**：任一加入回應 201，或 R 出現 C 的會籍。
- **需求依據**：FR-002、FR-007、US1-2、US1-7；API joinRoom、leaveRoom；DB D1。

#### C05 最後一席競爭

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST /join
- **意圖**：防止兩個並發加入同取最後一席。
- **前置條件**：Fixture「小明等候房」。
- **輸入**：B 與 C 就緒後同送 code=K、各自暱稱、各自 ID。
- **觀測通道**：兩回應及 members(R)。
- **預期輸出**：恰一個 201、另一個 409 ROOM_FULL。房內恰有 A 與勝出回應的會員，沒有落敗者。
- **必須不變**：A 原席。
- **預期 Red**：兩個 201，或兩回應拒絕導致空席閒置。
- **需求依據**：FR-002、FR-016、US1-2；API joinRoom；DB D1。

#### C06／C73 同憑證操作 ID 不可換請求

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST /、/join
- **意圖**：防止不同請求共用同一收據鍵分別提交。
- **前置條件**：環境「資料庫」；換房列建立兩個各一席的等候房。
- **輸入**：C06：A 用同 ID 先建小明房，再改 nickname=小明二；另列 A 建房後沿用建房 ID 對該房改送加入。C73：同一 C 憑證及 ID，並發送 code=K 與另房碼 K2 的加入，nickname 均小美。
- **觀測通道**：原及競爭回應；兩房 members；以勝出請求原樣重播。
- **預期輸出**：首次 201；不同請求為 409 OPERATION_CONFLICT。C73 恰一個 201、另一個 409 OPERATION_CONFLICT，只有勝出房新增 C。原樣重播回勝出收據。
- **必須不變**：原屋主與勝出的收據。
- **預期 Red**：競爭雙方均 201 或失敗房仍多一席。
- **需求依據**：FR-016；API 總則、createRoom、joinRoom；DB D1 收據鍵。

#### C07 單席準備不開局

- **類型**：TDD Slice
- **介面／seam**：B1、D1、D2／POST /R/ready
- **意圖**：防止只準備一席就開局。
- **前置條件**：Fixture「小明小華雙席」。
- **輸入**：A POST /R/ready。
- **觀測通道**：HTTP room、members(R)、savedGame(R)。
- **預期輸出**：200；只有 A.ready=true，B.ready=false，status=waiting、game=null，savedGame 無值。
- **必須不變**：兩席的身分及 B 原未準備值。
- **預期 Red**：B 未準備時已有 G 或房間 playing。
- **需求依據**：FR-003、US1-3；API markReady；DB D1、D2。

#### C08 並發準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1、D1、D2／POST /R/ready
- **意圖**：防止重疊準備為同房開兩局。
- **前置條件**：Fixture「小明小華雙席」。
- **輸入**：A、B 各送準備並發，其中 A 用原 ID 並發再送一次；全部完成後 A 原樣再送。
- **觀測通道**：全部回應、savedGame(R)、members(R)，讀兩原席最新同步。
- **預期輸出**：成功皆 200，A 收據重播全等；任一含已開局的快照及兩份最新同步，G 與 firstMemberId=A 一致、手數 0、棋盤全空，兩席 ready=true。
- **必須不變**：兩個原席。
- **預期 Red**：重送回不同 G，或最新雙席看見不同棋局。
- **需求依據**：FR-003、FR-016、US1-3；API markReady、syncRoom；DB D2。

#### C09／C78 等候離開後釋位且舊身分失權

- **類型**：TDD Slice
- **介面／seam**：B1、B3、D1／POST /R/leave、/join、/R/sync
- **意圖**：防止等候房釋位之後讓舊憑證沿用其權限。
- **前置條件**：Fixture「小明小華雙席」，A 已準備。
- **輸入**：B 離房；保存首讀後 C 以 K、小美加入；B 再送無 body 的同步。
- **觀測通道**：離房後先 members(R)、savedGame(R)，再看 C、B 的回應及 members(R)。
- **預期輸出**：離房 200；首讀只剩 A 且 ready=false，無棋局。C 加入 201 並取得原空席但 memberId 不等 B。B 同步 403 ROOM_FORBIDDEN。
- **必須不變**：R、K、A 原席。
- **預期 Red**：A 準備未清除、C 不能補位，或 B 仍可同步。
- **需求依據**：FR-007、FR-016、US1-7；API leaveRoom、joinRoom、syncRoom；DB D1。

#### C12 合法落子符合重力與輪替

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／POST /R/moves、/R/sync
- **意圖**：防止確認的落點及下一回合算錯。
- **前置條件**：Fixture「雙席空盤」。
- **輸入**：A 送 G/1/1；取得確認後 B 送 G/2/1。
- **觀測通道**：逐手回應、moves(G)，末手後 A、B 同步。
- **預期輸出**：均 200；落點依序為 (欄1,列1)、(欄1,列2)；手數 1、2，輪到 B、A，turnNumber 為 2、3。兩席末狀態盤面相同。
- **必須不變**：第二手前已確認的第 1 手。
- **預期 Red**：第二顆浮空或覆蓋第 1 顆，或第二手仍輪到 B。
- **需求依據**：FR-004、FR-005、US1-4；API playMove、syncRoom、GameSnapshot；DB D2。

#### C13 錯誤玩家

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /R/moves
- **意圖**：防止錯誤玩家的落子被確認。
- **前置條件**：Fixture「雙席空盤」。
- **輸入**：B 送 G/1/3
- **觀測通道**：HTTP 回應後先唯讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：409 WRONG_TURN。
- **必須不變**：觸發前已保存的棋步與棋局結果。
- **預期 Red**：B 的棋出現在欄 3。
- **需求依據**：FR-005、US1-5；API playMove；DB D2。

#### C14 錯誤手數與錯誤棋局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /R/moves
- **意圖**：防止錯誤手數與錯誤棋局的落子被確認。
- **前置條件**：Fixture「已確認一手」；錯棋局列另建立 G2。
- **輸入**：B 送 G/1/3；另列 B 送 G2/2/3 至 R
- **觀測通道**：HTTP 回應後先唯讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：兩列皆 409 STALE_TURN。
- **必須不變**：觸發前已保存的棋步與棋局結果。
- **預期 Red**：舊手數或異局請求新增一手。
- **需求依據**：FR-005、US1-5；API playMove；DB D2。

#### C15 滿欄

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /R/moves
- **意圖**：防止滿欄的落子被確認。
- **前置條件**：Fixture「雙席空盤」；依序在第 3 欄交替落 6 手。
- **輸入**：A 送 G/7/3
- **觀測通道**：HTTP 回應後先唯讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：409 COLUMN_FULL。
- **必須不變**：觸發前已保存的棋步與棋局結果。
- **預期 Red**：滿欄接受第 7 顆。
- **需求依據**：FR-005、US1-5；API playMove；DB D2。

#### C16 欄位上下界

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /R/moves
- **意圖**：防止欄位上下界的落子被確認。
- **前置條件**：Fixture「雙席空盤」。
- **輸入**：A 送 G/1/0 與 G/1/8，各用新資料列
- **觀測通道**：HTTP 回應後先唯讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：各為 400 INVALID_COLUMN 或 INVALID_REQUEST。
- **必須不變**：觸發前已保存的棋步與棋局結果。
- **預期 Red**：任一越界收到 200。
- **需求依據**：FR-005、US1-5；API playMove；DB D2。

#### C17 終局後拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /R/moves
- **意圖**：防止終局後拒絕落子的落子被確認。
- **前置條件**：Fixture「直連四終局」。
- **輸入**：B 送 G/8/3
- **觀測通道**：HTTP 回應後先唯讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：觸發前已保存的棋步與棋局結果。
- **預期 Red**：盤面多第 8 手或勝方遭改寫。
- **需求依據**：FR-005、US1-5；API playMove；DB D2。

#### C18／C72 同一手並發及延後重送

- **類型**：TDD Slice
- **介面／seam**：B2、D1、D2／POST /R/moves
- **意圖**：防止原操作重播新增棋步或改回原收據。
- **前置條件**：Fixture「雙席空盤」。
- **輸入**：A 同 ID 並發送 G/1/1 兩次；確認保存後 B 送 G/2/2，再以 A 原 ID 重送 G/1/1。
- **觀測通道**：HTTP 回應後先唯讀 savedGame(R)、moves(G)、members(R)。 同時比對三份原操作的 HTTP 狀態與收據。
- **預期輸出**：並發兩回都 200 且原收據相同，恰一手、輪到 B。延後重送仍是第 1 手原收據，總手數維持 2、輪到 A。
- **必須不變**：延後重送前的兩個棋步。
- **預期 Red**：並發產生兩手，或末次收據把 move 換成第 2 手。
- **需求依據**：FR-016、SC-003；API playMove、Receipt；DB D1、D2。

#### C19 同回合的不同操作競爭

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /R/moves
- **意圖**：防止不同操作同時提交得出同手兩筆。
- **前置條件**：Fixture「雙席空盤」。
- **輸入**：A 以不同 ID 並發送 G/1/1、G/1/2。
- **觀測通道**：HTTP 回應後先唯讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：恰一個 200；另一個以 409 拒絕，code 為 STALE_TURN 或 WRONG_TURN（同手且已換人，合約未給兩者優先順序）。保存恰一手，欄位等於勝出收據，下一手輪到 B。
- **必須不變**：先手及棋局識別。
- **預期 Red**：兩請求均 200 且各自確認不同棋步。
- **需求依據**：FR-005、FR-016；API playMove；DB D2。

#### C20／C22／C23 橫向及雙斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／POST /R/moves、/R/sync
- **意圖**：防止橫向或斜向連四漏判。
- **前置條件**：Fixture「雙席空盤」，每資料列獨立。
- **輸入**：從 A 開始依序交替落子。
  - C20 橫向：1,1,2,2,3,3,4。
  - C22 向右升高：5,2,6,3,5,4,5,4,7,4,2,5,5,2,6,3。
  - C23 向右降低：2,5,1,7,2,2,7,4,7,3,1,3,1,5,2,1。
- **觀測通道**：逐手回應；末手後先讀 savedGame(R)、moves(G)，再讀兩原席同步。
- **預期輸出**：終手前 result=in_progress；終手依各列為第 7、16、16 手，勝方 A、B、B。雙方均 finished、connect_four，winnerMemberId 等於該勝方，currentMemberId 與 turnNumber 為 null。
- **必須不變**：終手只追加一手，原棋步位置與順序不變。
- **預期 Red**：終手後仍 in_progress 或錯判其他勝方。
- **需求依據**：FR-006、US1-6；API playMove、GameSnapshot；DB D2。

#### C24／C25 滿盤和局與末手連四優先

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／POST /R/moves、/R/sync
- **意圖**：防止以填滿棋盤條件蓋過第 42 手的真實結果。
- **前置條件**：Fixture「雙席空盤」，每列獨立。
- **輸入**：從 A 交替依下列欄序提交。
  - C24：5,3,7,3,6,1,1,4,3,6,5,4,7,7,7,1,2,5,7,6,4,4,2,2,2,7,6,3,3,4,3,6,5,2,2,4,5,6,1,1,5,1。
  - C25：5,7,1,7,3,2,5,6,5,3,2,2,7,4,7,7,4,7,4,5,6,3,3,1,1,2,3,4,4,3,1,1,1,5,4,2,5,6,2,6,6,6。
- **觀測通道**：逐手回應；末手保存與兩席同步。
- **預期輸出**：第 41 手仍 in_progress；第 42 手後滿盤且鎖定。C24 為 draw、winnerMemberId=null；C25 為 connect_four、winnerMemberId=B。兩席結果一致，下一回合及手數欄位為 null。
- **必須不變**：前 41 手的欄列、顏色及順序。
- **預期 Red**：C24 判出勝方，或 C25 滿盤卻判 draw。
- **需求依據**：FR-006、US1-6；API playMove、GameSnapshot；DB D2。

#### C11／C21 雙頁七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／模式、等候及棋盤
- **意圖**：驗證兩位訪客共用一房一局並玩到直連四。
- **前置條件**：環境「身分與先手」，兩個獨立頁面。
- **輸入**：
  1. A、B 選「線上雙人」。A 填小明按「建立房間」，B 填小華與 A 看到的 K 後按「加入房間」。
  2. 兩頁各按「準備」，其中一頁重複操作。
  3. 依兩頁顯示的先手，交替按欄 1、2、1、2、1、2、1；每手由當前頁提交並觀察兩頁確認後再下一手。
- **觀測通道**：房碼、座位、盤面、手數、回合提示、結果及各欄可用狀態。
- **預期輸出**：
  1. 雙頁顯示同一 K、小明小華及各自座位。
  2. 雙頁均只出現一局 0 手空盤，同一席先走。當前頁顯示「輪到你了」，對手頁顯示「等待對手落子」且各欄停用。
  3. 雙頁逐手盤面一致，欄 1 形成先手的四顆直線，欄 2 為另一席三顆。第 7 手雙頁顯示先手獲勝且鎖盤。
- **必須不變**：開局後房間及席位；逐手保留前面已確認的棋子。
- **預期 Red**：第 7 手仍可操作棋盤，或雙頁勝方不同。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6；UI §3–5。

#### C26／C77 晚到同房或異房狀態

- **類型**：TDD Slice
- **介面／seam**：F2／實際棋盤、同步回應交付
- **意圖**：防止不適用的回應覆蓋畫面已確認狀態。
- **前置條件**：Fixture「雙席空盤」；環境「併發與順序」。
- **輸入**：C26 同房列：捕捉空盤同步回應，下一手由 A 下欄 1，先交付包含第 1 手的新版，再放行空盤舊回應。C77 異房列：在同一畫面離開另房後進 R，先交付 R 的第 1 手，再放行先前截留的 R2 回應，其 revision 選與 R 相同或較高。
- **觀測通道**：逐次記錄畫面盤面、已確認手數、當前玩家及可用欄。
- **預期輸出**：晚到回應後仍顯示 R、第 1 手欄 1、輪到 B。
- **必須不變**：較新快照已顯示的棋子與盤面上的當前回合。
- **預期 Red**：空盤出現、手數歸零，或畫面改到 R2。
- **需求依據**：FR-004、US1-4；API RoomSnapshot 及總則；UI §3.4、§5。

#### C28 同機雙人模式仍可行棋

- **類型**：TDD Slice
- **介面／seam**：F1、F2／同機雙人
- **意圖**：防止線上模式使原同機入口或輪替失效。
- **前置條件**：環境「身分與先手」，新頁。
- **輸入**：選「同機雙人」，依序在欄 1、欄 2 各下一手，回模式選單。
- **觀測通道**：畫面模式與棋盤、落點、輪替。
- **預期輸出**：出現同機棋盤，兩欄底格為不同顏色，落子後輪替，能返回模式選單。
- **必須不變**：第二手後第 1 顆仍在欄 1 底格。
- **預期 Red**：第 2 手仍以第 1 顆顏色落子。
- **需求依據**：FR-017、US1-8；UI §3 O5、§4。

#### C29 人機模式仍可行棋

- **類型**：TDD Slice
- **介面／seam**：F1、F2／人機對戰
- **意圖**：防止線上模式使原人機入口失去電腦回合。
- **前置條件**：環境「身分與先手」，新頁。
- **輸入**：選「人機對戰」，輪到玩家時按欄 1，等待電腦確認一手，再回模式選單。
- **觀測通道**：畫面模式、玩家與電腦席、可用欄、棋盤。
- **預期輸出**：畫面辨識兩席；電腦走棋期間停用輸入，確認後盤面恰增加一顆合法電腦棋；可返回選單。
- **必須不變**：玩家已確認的棋步。
- **預期 Red**：電腦輸入期間仍可由玩家新增一手，或無電腦棋。
- **需求依據**：FR-017、US1-8；UI §3 O5、§4。

#### C30 線上棋盤配色與鍵盤

- **類型**：TDD Slice
- **介面／seam**：F2／線上棋盤
- **意圖**：防止線上棋盤無法以鍵盤執行可用操作。
- **前置條件**：環境「身分與先手」，依 C11 進入空盤。
- **輸入**：先手以 Tab 聚焦欄 1 並按 Enter，對手以 Tab 聚焦欄 2 並按 Space。
- **觀測通道**：可聚焦欄按鈕、文字席位、實際落點及瀏覽器呈現樣式。
- **預期輸出**：兩顆棋分別在欄 1、2 的底格，席位有文字可讀，焦點在回合更新時保留。背景 #0B1630、棋盤 #15294B、紅 #F76472、黃 #FFD15C，字體堆疊為 system-ui、-apple-system、BlinkMacSystemFont、sans-serif。
- **必須不變**：第一顆棋及兩頁原席。
- **預期 Red**：聚焦後 Enter 無法落子，或盤面棋色與指定色碼不同。
- **需求依據**：FR-018、US1-8；UI §2、§3.4。

#### C27 真雙頁落子同步

- **類型**：NFR 驗證
- **介面／seam**：F2、B3／真雙頁棋盤與同步
- **意圖**：防止已確認的一手在 2 秒後才出現在對手畫面。
- **前置條件**：環境「資料庫」，兩個保持前景且在線的獨立頁面，本機無額外網路延遲。
- **量測步驟**：建立 4 局。每局由先手起交替按欄 1、2、3，每手等對手頁更新再下一手。以同一單調時基，取請求者確認成功到對手該棋子與新回合皆出現的差值，共 12 筆。
- **觀測通道**：兩頁的確認/棋盤/新回合事件及實際時間戳。
- **通過門檻**：12 筆全部 ≤ 2.000 秒。
- **執行時機**：US1 畫面及同步案例實作後，在隔離環境量測。
- **需求依據**：NFR-001、SC-002、FR-004、US1-4；研究 §2、§4；UI §4。
### US2 離線後在期限內續局

| Seams | 介面 | 能抓到 | 抓不到 |
|---|---|---|---|
| Store `play/leave/sync/assessRooms`，首讀 `savedGame/moves/members` | D1、D2、D3 | 固定原席、時間及命令效果，可辨認目標操作後已保存的裁定及棋步 | HTTP 認證、接線與畫面；`members` 只提供仍有有效座位的時間 |
| POST moves、leave、sync | B2、B3 | 拒絕狀態、原席資格、可讀結果及續期 | 若排程介入，無法單靠終態確定誰先寫入 |
| 真實原分頁暫離、恢復或離開 | F3 | 等待提示、保留盤面、原頁恢復及鎖盤 | 寫入交易的來源 |

#### 到期案例共用資料與首讀

A 的最後已確認在線固定為 T0。於 T+30 觸發時，B 在線列使用 T+29、B 暫離但未到期列使用 T+10、雙方到期列使用 T0。以各環境的公開同步建立最後在線時間，於推進至觸發點前確認 `members(R)` 保存的時間；期間無其他請求。預設一手欄 1 且 B 當前，需 A 當前時先合法下兩手欄 1、2，再生成同一組在線時間。若 B 是目標且仍離線，請求直接用 B 原席發出，期間不先送同步。若案例由 B 在 A 到期後同步返回，先確認 B 未到期限。關鍵命令走兩條獨立資料線，同一列分別以隔離 Store 及 B2 或 B3 HTTP 執行。每條路線先由 `savedGame(R)`、`moves(G)`、`members(R)` 讀保存效果，再送任何會續期或評估的命令。Store 環境由建立前提到首讀均無 HTTP context，Store 時鐘使用同一列 Instant。HTTP 若無法隔離排程，驗傳輸、授權與可讀終態，寫入歸因由 Store 案取證。尚未終局時 `savedGame.result=in_progress`，暫停狀態另比對 Store 回傳 room.status 或 HTTP 同步的公開快照。
#### C40 到期原席同步可讀勝負

- **類型**：TDD Slice
- **介面／seam**：D3、D2、B3／Store.sync、POST /R/sync
- **意圖**：防止到期同步未保留原資格或應有裁定。
- **前置條件**：Fixture「Store 已確認一手」或「已確認一手」；依本節共用資料建立最後在線。
- **輸入**：B 的保存時間 T+29；T+30 原席 A 送同步。Store.sync(R,A hash,固定 Clock)，HTTP POST /R/sync 無 body。
- **觀測通道**：目標操作回傳或拒絕後，先從 savedGame(R)、moves(G)、members(R) 取證；另比對公開回傳或 HTTP 回應。
- **預期輸出**：回傳 finished、timeout、勝方 B，HTTP 200 且 canAct=false。首讀保存同裁定。
- **必須不變**：A、B 的最後在線時間，及原棋步。
- **預期 Red**：原席 canAct=true、A 的最後在線被更新，或首讀沒有 timeout。
- **需求依據**：FR-010、FR-011、FR-015、US2-4；API syncRoom、總則；DB D2、D3。

#### C47 一席到期而另一席仍可返回

- **類型**：TDD Slice
- **介面／seam**：D3、D2、B3／Store.sync、POST /R/sync
- **意圖**：防止到期同步未保留原資格或應有裁定。
- **前置條件**：Fixture「Store 已確認一手」或「已確認一手」；依本節共用資料建立最後在線。
- **輸入**：B 的保存時間 T+10；T+30 原席 A 送同步。Store.sync(R,A hash,固定 Clock)，HTTP POST /R/sync 無 body。
- **觀測通道**：目標操作回傳或拒絕後，先從 savedGame(R)、moves(G)、members(R) 取證；另比對公開回傳或 HTTP 回應。
- **預期輸出**：回傳 paused，HTTP 200 且 canAct=false；仍 in_progress、無勝方。
- **必須不變**：A、B 的最後在線時間，及原棋步。
- **預期 Red**：把 B 尚未返回判為 timeout 或 void。
- **需求依據**：FR-010、FR-011、FR-015、US2-4；API syncRoom、總則；DB D2、D3。

#### C51 未到期對手同步返回後獲勝

- **類型**：TDD Slice
- **介面／seam**：D3、D2、B3／Store.sync、POST /R/sync
- **意圖**：防止到期同步未保留原資格或應有裁定。
- **前置條件**：Fixture「Store 已確認一手」或「已確認一手」；依本節共用資料建立最後在線。
- **輸入**：B 的保存時間 T+10；T+30 原席 B 送同步。Store.sync(R,B hash,固定 Clock)，HTTP POST /R/sync 無 body。
- **觀測通道**：目標操作回傳或拒絕後，先從 savedGame(R)、moves(G)、members(R) 取證；另比對公開回傳或 HTTP 回應。
- **預期輸出**：回傳 finished、timeout、勝方 B；保存 B 的確認時間 T+30 及同一裁定。
- **必須不變**：A 最後在線 T0，及原棋步。
- **預期 Red**：等待一直維持、錯判作廢，或 B 未取得勝方。
- **需求依據**：FR-010、FR-011、FR-015、US2-4；API syncRoom、總則；DB D2、D3。

#### C52 雙方同時到期的同步

- **類型**：TDD Slice
- **介面／seam**：D3、D2、B3／Store.sync、POST /R/sync
- **意圖**：防止到期同步未保留原資格或應有裁定。
- **前置條件**：Fixture「Store 已確認一手」或「已確認一手」；依本節共用資料建立最後在線。
- **輸入**：B 的保存時間 T+0；T+30 原席 A 送同步。Store.sync(R,A hash,固定 Clock)，HTTP POST /R/sync 無 body。
- **觀測通道**：目標操作回傳或拒絕後，先從 savedGame(R)、moves(G)、members(R) 取證；另比對公開回傳或 HTTP 回應。
- **預期輸出**：回傳 finished、void、無勝方，HTTP 200、canAct=false；首讀已保存作廢。
- **必須不變**：兩席時間 T0，及原棋步。
- **預期 Red**：首讀仍進行中、選出勝方或有席續期。
- **需求依據**：FR-010、FR-011、FR-015、US2-4；API syncRoom、總則；DB D2、D3。

#### C59 晚於期限的原席同步不能改判

- **類型**：TDD Slice
- **介面／seam**：D3、D2、B3／Store.sync、POST /R/sync
- **意圖**：防止到期同步未保留原資格或應有裁定。
- **前置條件**：Fixture「Store 已確認一手」或「已確認一手」；依本節共用資料建立最後在線。 在 T+30 先依 C40 完成裁定及首讀。
- **輸入**：B 的保存時間 T+29；T+31 原席 A 送同步。Store.sync(R,A hash,固定 Clock)，HTTP POST /R/sync 無 body。
- **觀測通道**：目標操作回傳或拒絕後，先從 savedGame(R)、moves(G)、members(R) 取證；另比對公開回傳或 HTTP 回應。
- **預期輸出**：回傳先前已保存的 finished、timeout、勝方 B，HTTP 200 且 canAct=false。
- **必須不變**：終局、原棋步、A 與 B 的最後在線時間。
- **預期 Red**：重設 A 的最後在線期限，或將既有終局改為進行中。
- **需求依據**：FR-010、FR-011、FR-015、US2-4；API syncRoom、總則；DB D2、D3。

#### C41 過期當前席落子仍保存逾時勝負

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B2／Store.play、POST /R/moves
- **意圖**：防止拒絕落子時遺漏獨立的應存裁定或凍盤。
- **前置條件**：Fixture「Store 已確認一手」或「已確認一手」；依本節共用資料建立最後在線。
- **輸入**：B 保存時間 T+29；T+30 由原席 A 送 G/3/3。Store.play(R,A hash,新 ID,對應 requestHash,G,3,3,T+30)。
- **觀測通道**：目標操作回傳或拒絕後，先從 savedGame(R)、moves(G)、members(R) 取證；另比對公開回傳或 HTTP 回應。
- **預期輸出**：Store 不確認棋步、HTTP 403 RECONNECT_EXPIRED；首讀 savedGame 為 timeout，B 勝。
- **必須不變**：已保存棋步逐筆、已確認手數及仍可讀的原最後在線時間。
- **預期 Red**：首讀仍為 in_progress，或多出第三手。
- **需求依據**：FR-005、FR-009、FR-010、FR-015、US2-4；API playMove、總則；DB D2、D3。

#### C42 在線當前席落子須先保存逾時勝負

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B2／Store.play、POST /R/moves
- **意圖**：防止拒絕落子時遺漏獨立的應存裁定或凍盤。
- **前置條件**：Fixture「Store 已確認一手」或「已確認一手」；依本節共用資料建立最後在線。
- **輸入**：B 保存時間 T+29；T+30 由原席 B 送 G/2/3。Store.play(R,B hash,新 ID,對應 requestHash,G,2,3,T+30)。
- **觀測通道**：目標操作回傳或拒絕後，先從 savedGame(R)、moves(G)、members(R) 取證；另比對公開回傳或 HTTP 回應。
- **預期輸出**：Store 不確認棋步、HTTP 409 GAME_FINISHED；首讀 savedGame 為 timeout，B 勝。
- **必須不變**：已保存棋步逐筆、已確認手數及仍可讀的原最後在線時間。
- **預期 Red**：錯回成功落子，或首讀沒有 B 勝。
- **需求依據**：FR-005、FR-009、FR-010、FR-015、US2-4；API playMove、總則；DB D2、D3。

#### C48 未到期但仍暫離的當前席不能靠落子返回

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B2／Store.play、POST /R/moves
- **意圖**：防止拒絕落子時遺漏獨立的應存裁定或凍盤。
- **前置條件**：Fixture「Store 已確認一手」或「已確認一手」；依本節共用資料建立最後在線。
- **輸入**：B 保存時間 T+10；T+30 由原席 B 送 G/2/3。Store.play(R,B hash,新 ID,對應 requestHash,G,2,3,T+30)。
- **觀測通道**：目標操作回傳或拒絕後，先從 savedGame(R)、moves(G)、members(R) 取證；另比對公開回傳或 HTTP 回應。
- **預期輸出**：Store 不確認棋步、HTTP 409 GAME_PAUSED；首讀 savedGame 為 in_progress、無勝方，應維持等待。
- **必須不變**：已保存棋步逐筆、已確認手數及仍可讀的原最後在線時間。
- **預期 Red**：B 的 lastSeenAt 更新成 T+30 或落子成功。
- **需求依據**：FR-005、FR-009、FR-010、FR-015、US2-4；API playMove、總則；DB D2、D3。

#### C53 雙過期的當前席落子仍保存作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B2／Store.play、POST /R/moves
- **意圖**：防止拒絕落子時遺漏獨立的應存裁定或凍盤。
- **前置條件**：Fixture「Store 已確認一手」或「已確認一手」；依本節共用資料建立最後在線。
- **輸入**：B 保存時間 T+0；T+30 由原席 A 送 G/3/3。Store.play(R,A hash,新 ID,對應 requestHash,G,3,3,T+30)。
- **觀測通道**：目標操作回傳或拒絕後，先從 savedGame(R)、moves(G)、members(R) 取證；另比對公開回傳或 HTTP 回應。
- **預期輸出**：Store 不確認棋步、HTTP 403 RECONNECT_EXPIRED；首讀 savedGame 為 void、無勝方。
- **必須不變**：已保存棋步逐筆、已確認手數及仍可讀的原最後在線時間。
- **預期 Red**：首讀仍未作廢或多落一手。
- **需求依據**：FR-005、FR-009、FR-010、FR-015、US2-4；API playMove、總則；DB D2、D3。

#### C43 到期席離開須保存逾時且拒絕

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B3／Store.leave、POST /R/leave
- **意圖**：防止離開改寫到期當下應有的判定。
- **前置條件**：Fixture「Store 已確認一手」或「已確認一手」；依本節共用資料建立最後在線。
- **輸入**：B 保存時間 T+29；T+30 由 A 使用原身分送離開。Store.leave(R,A hash,新 ID,對應 requestHash,固定 Clock)，HTTP body 只含該 ID。
- **觀測通道**：目標操作回傳或拒絕後，先從 savedGame(R)、moves(G)、members(R) 取證；另比對公開回傳或 HTTP 回應。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；首讀 savedGame 為 timeout，B 勝；不執行主動離開，敘明釋位的列以有效 members 回讀確認。
- **必須不變**：已保存棋步逐筆、已確認手數及仍可讀的原最後在線時間。
- **預期 Red**：首讀未判 timeout，或 A 被當成主動認輸。
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4；API leaveRoom、總則；DB D1–D3。

#### C44 在線勝方離開先保存逾時結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B3／Store.leave、POST /R/leave
- **意圖**：防止離開改寫到期當下應有的判定。
- **前置條件**：Fixture「Store 已確認一手」或「已確認一手」；依本節共用資料建立最後在線。
- **輸入**：B 保存時間 T+29；T+30 由 B 使用原身分送離開。Store.leave(R,B hash,新 ID,對應 requestHash,固定 Clock)，HTTP body 只含該 ID。
- **觀測通道**：目標操作回傳或拒絕後，先從 savedGame(R)、moves(G)、members(R) 取證；另比對公開回傳或 HTTP 回應。
- **預期輸出**：HTTP 200 且 leave 收據、room=null；首讀 savedGame 為 timeout，B 勝；B 釋位，敘明釋位的列以有效 members 回讀確認。
- **必須不變**：已保存棋步逐筆、已確認手數及仍可讀的原最後在線時間。
- **預期 Red**：離房改判 A 勝或 resignation。
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4；API leaveRoom、總則；DB D1–D3。

#### C49 未過期但暫離的席位仍可認輸

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B3／Store.leave、POST /R/leave
- **意圖**：防止離開改寫到期當下應有的判定。
- **前置條件**：Fixture「Store 已確認一手」或「已確認一手」；依本節共用資料建立最後在線。
- **輸入**：B 保存時間 T+10；T+30 由 B 使用原身分送離開。Store.leave(R,B hash,新 ID,對應 requestHash,固定 Clock)，HTTP body 只含該 ID。
- **觀測通道**：目標操作回傳或拒絕後，先從 savedGame(R)、moves(G)、members(R) 取證；另比對公開回傳或 HTTP 回應。
- **預期輸出**：HTTP 200 且 leave 收據、room=null；首讀 savedGame 為 resignation，A 勝；B 釋位，敘明釋位的列以有效 members 回讀確認。
- **必須不變**：已保存棋步逐筆、已確認手數及仍可讀的原最後在線時間。
- **預期 Red**：命令替 B 續期、誤判 timeout 或沒有保存認輸。
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4；API leaveRoom、總則；DB D1–D3。

#### C54 雙過期離開須保存作廢且拒絕

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B3／Store.leave、POST /R/leave
- **意圖**：防止離開改寫到期當下應有的判定。
- **前置條件**：Fixture「Store 已確認一手」或「已確認一手」；依本節共用資料建立最後在線。
- **輸入**：B 保存時間 T+0；T+30 由 A 使用原身分送離開。Store.leave(R,A hash,新 ID,對應 requestHash,固定 Clock)，HTTP body 只含該 ID。
- **觀測通道**：目標操作回傳或拒絕後，先從 savedGame(R)、moves(G)、members(R) 取證；另比對公開回傳或 HTTP 回應。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；首讀 savedGame 為 void、無勝方；不執行主動離開，敘明釋位的列以有效 members 回讀確認。
- **必須不變**：已保存棋步逐筆、已確認手數及仍可讀的原最後在線時間。
- **預期 Red**：離開回成功認輸或首讀仍未作廢。
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4；API leaveRoom、總則；DB D1–D3。

#### C56 單席到期的定時評估

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.assessRooms
- **意圖**：防止單次定時評估未提交應有的終局。
- **前置條件**：Fixture「Store 已確認一手」或「已確認一手」；依本節共用資料建立最後在線。
- **輸入**：T+30 僅呼叫一次 assessRooms(固定 Clock)。資料列：B 最後在線 T+29 → 保存 timeout、B 勝；B 最後在線 T+10 → savedGame 維持 in_progress、無勝方。暫停狀態無直接 Store 房況唯讀入口，完整保存 paused 另見風險。
- **觀測通道**：目標操作回傳或拒絕後，先從 savedGame(R)、moves(G)、members(R) 取證；另比對公開回傳或 HTTP 回應。
- **預期輸出**：B 最後在線 T+29 → 保存 timeout、B 勝；B 最後在線 T+10 → savedGame 維持 in_progress、無勝方。暫停狀態無直接 Store 房況唯讀入口，完整保存 paused 另見風險。
- **必須不變**：已保存棋步逐筆、已確認手數及仍可讀的原最後在線時間。
- **預期 Red**：已需裁定的資料列首讀仍為 in_progress，或暫離列出現勝方。
- **需求依據**：FR-009、FR-010、FR-015、US2-4；plan 系統介面盤點評估段；DB D2、D3。

#### C57 雙過期的定時評估

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.assessRooms
- **意圖**：防止單次定時評估未提交應有的終局。
- **前置條件**：Fixture「Store 已確認一手」或「已確認一手」；依本節共用資料建立最後在線。
- **輸入**：T+30 僅呼叫一次 assessRooms(固定 Clock)。資料列：B 最後在線 T0 → 保存 void、無勝方。
- **觀測通道**：目標操作回傳或拒絕後，先從 savedGame(R)、moves(G)、members(R) 取證；另比對公開回傳或 HTTP 回應。
- **預期輸出**：B 最後在線 T0 → 保存 void、無勝方。
- **必須不變**：已保存棋步逐筆、已確認手數及仍可讀的原最後在線時間。
- **預期 Red**：已需裁定的資料列首讀仍為 in_progress，或暫離列出現勝方。
- **需求依據**：FR-009、FR-010、FR-015、US2-4；plan 系統介面盤點評估段；DB D2、D3。

#### C31 房外憑證不能使用受保護端點

- **類型**：TDD Slice
- **介面／seam**：B1、B2、B3／ready、moves、sync、leave
- **意圖**：防止某個端點授權了房外訪客。
- **前置條件**：Fixture「小明小華雙席」供 ready；「已確認一手」供三個其他端點。分列新環境，C 持正確 R 與自身 Bearer。
- **輸入**：C 各自 POST /R/ready 新 ID、/R/moves G/2/3、/R/sync 無 body、/R/leave 新 ID。
- **觀測通道**：各 HTTP 回應與 Store 的唯讀首讀。
- **預期輸出**：每列 403 ROOM_FORBIDDEN，整份回應無快照、席位或訊息資料。
- **必須不變**：原席、準備、最後在線、棋盤與結果。
- **預期 Red**：任一端點回 200、揭露資料或改變保存狀態。
- **需求依據**：FR-011、FR-016；API 各操作與總則。B4 的個別讀寫見 C67。

#### C32／C33 進行中與暫停中的合法離開

- **類型**：TDD Slice
- **介面／seam**：B3、D2、F3／離開、原收據、對手棋盤
- **意圖**：防止具資格者離開時沒有裁定對手獲勝。
- **前置條件**：Fixture「已確認一手」。進行中列固定 T0；暫停列於 T+5 由 B 同步確認 A 暫離，再由 A 原身分直接離開。
- **輸入**：A POST /R/leave，原 ID 再送一次；進行中畫面列由小明按「離開房間」，確認「離開將判為認輸」。
- **觀測通道**：第一次及重送 HTTP、savedGame、moves、members 首讀；另觀察 B 原頁。
- **預期輸出**：兩列首次與重送皆 200、同一 leave 收據、room=null，保存 resignation、B 勝，A 有效席釋出。B 畫面顯示「小華獲勝。小明已認輸」且各欄停用。
- **必須不變**：原已確認一手、原棋局及 B 身分。
- **預期 Red**：B 無勝方、A 重送改判或重送收到與原收據不同的結果。
- **需求依據**：FR-008、FR-016、US2-1；API leaveRoom；UI §3 O3、§4；DB D2。

#### C34／C60 末手先完成，離開不能改判

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／落子後離開
- **意圖**：防止完成連四後的離開覆蓋原結果。
- **前置條件**：Fixture「終局前一手」，時間 T0。
- **輸入**：A 送 G/7/1；收到 200 且連四已保存後，B 用新 ID POST /R/leave。另在隔離頁面觀察原終局結果。
- **觀測通道**：兩次回應；第七手後及離開後各先唯讀 savedGame、moves、members。
- **預期輸出**：離開 200、B 釋位；都為 connect_four、A 勝、7 手。
- **必須不變**：終局、勝方及七手盤面。
- **預期 Red**：離開後 result=resignation 或勝方改為 B。
- **需求依據**：FR-006、FR-008、FR-016、US1-6；API playMove、leaveRoom；DB D2。

#### C61 認輸先完成，末手不得追加

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／離開後落子
- **意圖**：防止認輸後的原合法末手被寫入。
- **前置條件**：Fixture「終局前一手」，時間 T0。
- **輸入**：B POST /R/leave；收到 200 且 resignation 已保存後，A 送 G/7/1。
- **觀測通道**：認輸及落子各回應後先唯讀 savedGame、moves、members。
- **預期輸出**：離開判 A 勝，落子 409 GAME_FINISHED；首讀仍 resignation、A 勝，6 手。
- **必須不變**：認輸前六手，及第二次操作前已存的終局。
- **預期 Red**：落子後改為第七手連四，或結果被覆蓋。
- **需求依據**：FR-005、FR-008、FR-016、US2-1；API playMove、leaveRoom；DB D2。

#### C35／C36／C37 五秒門檻的兩種原席

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／落子、同步及首讀
- **意圖**：防止暫離門檻出現提早鎖盤或跨過門檻仍可落子。
- **前置條件**：Fixture「已確認一手」供 B 當前；A 當前列先合法完成欄 1、2。A 時間 T0，B 在 T+4 同步，之後停送。
- **輸入**：以獨立資料列操作：C35 B 在 T+4.999999 送 G/2/3；C36 B 在 T+5 送 G/2/3；C37 B 在 T+5.000001 送 G/2/3，另列由 A 在 T+5 與 T+5.000001 各送 G/3/3。A 直接以原 Bearer 落子，不先同步。
- **觀測通道**：各 HTTP 及保存棋步、在線時間首讀。拒絕列首讀後由 B 同步確認等待狀態，畫面提示由 C38 驗。
- **預期輸出**：C35 為 200，棋步在欄 3 底格。C36、C37 為 409 GAME_PAUSED、凍結盤面，B 的同步後仍 paused。
- **必須不變**：雙席原最後在線；拒絕前已保存的棋步與結果，成功列追加前的原棋步。
- **預期 Red**：T+4.999999 拒絕，或達 5 秒時任一原席仍能追加棋步。
- **需求依據**：FR-005、FR-009、FR-010、US2-2；API playMove、syncRoom；DB D3。

#### C39 重啟沿用棋局及原期限

- **類型**：TDD Slice
- **介面／seam**：B3、B1、D2、D3／重啟後原席同步與加入
- **意圖**：防止重啟重置在線期限或讓房碼接管原席。
- **前置條件**：Fixture「已確認一手」；原兩席最後確認 T0；同案保留資料庫、R、G、K 與兩份憑證。
- **輸入**：在 T+10 停服務，於 T+28 使用同庫重新啟動。首讀後以 C 用 K、小美加入；各用隔離列驗 A 原席：一列 B 先在 T+29 返回、A 同在 T+29 返回，另一列 B 於 T+29 返回、A 至 T+30 才同步。
- **觀測通道**：重啟後先唯讀 savedGame、moves、members，再看加入及同步快照。
- **預期輸出**：重啟首讀的一手、原席與 T0 相同。C 收到 409 ROOM_UNAVAILABLE。T+29 列恢復 playing、A 原座、輪到 B；T+30 列 A 只可讀 timeout、B 勝、canAct=false，A 時間仍 T0。
- **必須不變**：R、G、原席身分、已確認一手及其落點。
- **預期 Red**：重啟後手數 0、C 佔到原席，或 T+30 的 A 仍可續期。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3、US2-4；API joinRoom、syncRoom；研究 §3–4。

#### C58／C79 落子不續期及原收據重播

- **類型**：TDD Slice
- **介面／seam**：B2、D3／POST /R/moves、Store.members
- **意圖**：防止確認或重播落子順便延長在線期限。
- **前置條件**：Fixture「雙席空盤」，兩席最後同步 T0。
- **輸入**：A 在 T+1 送 G/1/1，在 T+2 重送同 ID。C58/C79 的訊息部分由 US3 的 C64、C70 使用同一時間對照。
- **觀測通道**：每次 HTTP 回應後先 members(R)、moves(G)。
- **預期輸出**：兩次皆 200、原棋步收據全等，恰一手且輪到 B；A、B lastSeenAt 均 T0。
- **必須不變**：第一次後已確認的棋步，其前後兩席 T0。
- **預期 Red**：首次確認或重播把 A 時間寫成 T+1 或 T+2。
- **需求依據**：FR-010、FR-016；API playMove、Receipt；DB D3。

#### C38／C62 原分頁短暫斷線、續局及逾期

- **類型**：Acceptance Journey
- **介面／seam**：F3、B3／原頁等待與重整
- **意圖**：驗證舊席以最後確認盤面接回，並能看見逾期結果。
- **前置條件**：環境「時間」與雙頁；每分支重新建立「已確認一手」的瀏覽器等價局面。
- **輸入**：
  1. 原兩頁確認同一房及欄 1 的第一手，隔離 A 頁並以控時推進到 T+5，保留 B 同步。
  2. 續局列：B 在 T+28 再確認在線後，T+29 恢復 A 原頁連線並重整。逾期列：B 保持前景且在 T+29 已確認在線，A 到 T+30 才恢復原頁並重整。
  3. 續局列由 B 下一手欄 2；逾期列觀察雙頁欄按鈕及原席結果。
- **觀測通道**：雙頁房與席、重連提示、盤面、手數及回合；原頁同步資格。
- **預期輸出**：
  1. B 顯示「等待重連」，保留第 1 手並鎖盤。
  2. 續局列回原席原局，第 1 手及輪到 B 一致。逾期列兩頁顯示 B 獲勝及對手重連逾時，A 的同步 canAct=false。
  3. 續局列雙方看到第 2 手在欄 2 底格，輪到 A。逾期列維持一手並鎖盤。
- **必須不變**：原棋局、原席及欄 1 的第一手。
- **預期 Red**：期限內重整建立新席、盤面遺失，或到期原席仍能下棋。
- **需求依據**：FR-004、FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4；UI §3 O3、§4–5；API syncRoom。
### US3 在同一房間交換訊息

| Seams | 介面 | 能抓到 | 抓不到 |
|---|---|---|---|
| POST、GET /R/messages，重啟後由同一原席回讀 | B4、D4 | 會籍、碼位、排序、收據、跨重啟保存 | 雙席均過期後無公開清單可驗是否有隱藏寫入；HTTP 排程歸因 |
| Store 的唯讀 savedGame/moves/members | D2、D3 | 聊天後棋局及在線時間的保存值 | 訊息寫入與序號 |
| 房內聊天、重整及房外頁面 | F4 | 原文呈現、暱稱、順序與隔離 | 競爭交易及權限拒絕的保存歸因 |

C45、C46、C50、C55 共用 US2 到期資料。使用 B4 HTTP 觸發，保存首讀的三個 Store 查詢先執行，且全程停送非目標請求。再以仍具會籍的原席 GET /R/messages；此讀取依合約不更新最後在線或棋局。HTTP 排程隔離尚未證實，可辨識結果及可讀寫入效果，裁定寫入者見風險。
#### C64 合法訊息原文、原作者與棋盤隔離

- **類型**：TDD Slice
- **介面／seam**：B4、D4、D2、D3／POST、GET /R/messages 及 Store 首讀
- **意圖**：防止合法聊天寫入污染棋局或訊息內容。
- **前置條件**：Fixture「已確認一手」，原 A、B 最後同步 T0，無訊息。
- **輸入**：T+1 A POST messageText=「你好」；T+2 B POST messageText=「收到」，各新 ID。
- **觀測通道**：每次成功立即唯讀 savedGame、moves、members；兩位原席分別 GET。
- **預期輸出**：兩次 200；送出收據的 message 為序號 1、2，對應原 senderMemberId、暱稱小明、小華與原文。兩席 GET 200 且完整陣列按相同順序。回傳的 room.game 保留一手及輪到 B。
- **必須不變**：盤面、手數、輪替、結果及兩席 lastSeenAt=T0。
- **預期 Red**：訊息互換作者、序號反轉，或送訊息使 B 換手或續期。
- **需求依據**：FR-010、FR-012、FR-015、US3-1；API sendMessage、listMessages；DB D2–D4。

#### C65／C66 訊息空白及碼位門檻

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET /R/messages
- **意圖**：防止訊息驗證錯誤時改變既有排序。
- **前置條件**：Fixture「兩則已確認訊息」，每列開新資料。
- **輸入**：C65 A 送兩個 ASCII 空格。C66 A 分別送 99、100、101 個「😀」碼位，無其他字元。
- **觀測通道**：POST 回應及 B GET /R/messages。
- **預期輸出**：空白為 400 MESSAGE_BLANK，101 為 400 MESSAGE_TOO_LONG。99、100 各 200 且留下完整原字串與序號 3。拒絕列清單仍恰兩筆。
- **必須不變**：原序號 1、2 的內容、發送者和順序。
- **預期 Red**：100 個補充平面碼位因代理對被錯判超長，或空白/101 字得到 200 及新序號。
- **需求依據**：FR-013、US3-2；spec Assumptions、API sendMessage、MessageList；DB D4。

#### C67 房外訪客讀取及傳送均遭拒絕

- **類型**：TDD Slice
- **介面／seam**：B4、D4／GET、POST /R/messages
- **意圖**：防止房外身分取得或修改房內訊息。
- **前置條件**：Fixture「兩則已確認訊息」；C 有 R、K、自身有效 Bearer，但無會籍。
- **輸入**：兩個隔離列：C GET /R/messages；C POST /R/messages 新 ID，messageText=「房外」；原 B 於各列拒絕後 GET。
- **觀測通道**：C 狀態與整份 HTTP 回應，B 查看有權限的原清單。
- **預期輸出**：兩列均為 403 ROOM_FORBIDDEN，回應無房間或訊息內容；B 仍只看到原兩則。
- **必須不變**：原兩則的序號、作者與內容。
- **預期 Red**：GET 洩漏原文，或 POST 後 B 看到「房外」。
- **需求依據**：FR-013、FR-016、SC-005、US3-2；API sendMessage、listMessages。

#### C68 GET 訊息不寫棋局或在線時間

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／GET /R/messages 與 Store 首讀
- **意圖**：防止唯讀聊天查詢更新原席在線時間。
- **前置條件**：Fixture「兩則已確認訊息」，A、B 最後在線 T0。
- **輸入**：T+3，A GET /R/messages 無 body。
- **觀測通道**：GET 回應後先唯讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：200，完整原兩筆按 1、2 排列；A 最後在線仍 T0。
- **必須不變**：兩席最後在線、棋局及原棋步。
- **預期 Red**：A 的最後在線被寫為 T+3 或棋盤增加一手。
- **需求依據**：FR-010、FR-012、FR-015；API listMessages；DB D2、D3。

#### C70 聊天並發序號及同請求重送

- **類型**：TDD Slice
- **介面／seam**：B4、D4、D3／POST、GET /R/messages
- **意圖**：防止聊天在競爭或回應遺失後重播時重複提交。
- **前置條件**：Fixture「已確認一手」，兩席最後在線 T0，訊息空。
- **輸入**：T+1 並發送 A「你好」、B「收到」與一次同 ID 的 A 重送。另獨立列在 A 的送出已由 B GET 確認序號後，丟棄 A 的首次回應，T+2 以原 ID、原文重送。
- **觀測通道**：各可見回應、B GET 清單、每次後先以 Store 讀在線及棋局。
- **預期輸出**：並發列恰兩筆，序號集合為 1、2，依序讀回；A 的兩次 200 收據全等，作者與原文對應。不預設 A、B 先後。遺失列恰一筆，重送 200，收據 message 等於首次保存的序號、作者及原文。
- **必須不變**：兩席 lastSeenAt=T0，原棋步、回合及結果。
- **預期 Red**：重送增加第 2 或第 3 則、同時分配同一序號，或原收據換了序號。
- **需求依據**：FR-010、FR-012、FR-015、FR-016；API sendMessage、Receipt；DB D1、D3、D4。

#### C45 過期席發訊息拒絕且判對手勝

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST /R/messages、Store 首讀及有權 GET
- **意圖**：防止到期的發訊息路徑產生不合資格的效果。
- **前置條件**：Fixture「已確認一手」，空訊息，套用本節到期資料。
- **輸入**：B 最後在線 T+29；T+30 原席 A POST messageText=「將軍」，新 ID。
- **觀測通道**：POST 後立即 savedGame(R)、moves(G)、members(R)；再依本列會籍讀 GET。
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 timeout、B 勝。B 讀到空清單。
- **必須不變**：原棋步、手數及兩席原最後在線時間。
- **預期 Red**：A 的字串出現在清單，或首讀沒有逾時勝方。
- **需求依據**：FR-010、FR-012、FR-013、FR-015；API 總則、sendMessage、listMessages；DB D2–D4。

#### C46 未過期的在線勝方仍可聊天

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST /R/messages、Store 首讀及有權 GET
- **意圖**：防止到期的發訊息路徑產生不合資格的效果。
- **前置條件**：Fixture「已確認一手」，空訊息，套用本節到期資料。
- **輸入**：B 最後在線 T+29；T+30 原席 B POST messageText=「將軍」，新 ID。
- **觀測通道**：POST 後立即 savedGame(R)、moves(G)、members(R)；再依本列會籍讀 GET。
- **預期輸出**：200、回傳 B 的訊息收據；首讀 timeout、B 勝。B 讀到恰一筆序號 1、暱稱小華、原文「將軍」。
- **必須不變**：原棋步、手數及兩席原最後在線時間。
- **預期 Red**：合法訊息失敗、未保存，或沒得到 B 勝。
- **需求依據**：FR-010、FR-012、FR-013、FR-015；API 總則、sendMessage、listMessages；DB D2–D4。

#### C50 未過期但暫離的原席仍可聊天

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST /R/messages、Store 首讀及有權 GET
- **意圖**：防止到期的發訊息路徑產生不合資格的效果。
- **前置條件**：Fixture「已確認一手」，空訊息，套用本節到期資料。
- **輸入**：B 最後在線 T+10；T+30 原席 B POST messageText=「將軍」，新 ID。
- **觀測通道**：POST 後立即 savedGame(R)、moves(G)、members(R)；再依本列會籍讀 GET。
- **預期輸出**：200、回傳 B 的訊息收據；首讀 in_progress、無勝方；回傳房間 paused。B 讀到恰一筆序號 1、暱稱小華、原文「將軍」。
- **必須不變**：原棋步、手數及兩席原最後在線時間。
- **預期 Red**：訊息使 B 變在線、恢復行棋或過早裁定。
- **需求依據**：FR-010、FR-012、FR-013、FR-015；API 總則、sendMessage、listMessages；DB D2–D4。

#### C55 雙過期的發訊息須拒絕且保存作廢

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST /R/messages、Store 首讀及有權 GET
- **意圖**：防止到期的發訊息路徑產生不合資格的效果。
- **前置條件**：Fixture「已確認一手」，空訊息，套用本節到期資料。
- **輸入**：B 最後在線 T0；T+30 原席 A POST messageText=「將軍」，新 ID。
- **觀測通道**：POST 後立即 savedGame(R)、moves(G)、members(R)；再依本列會籍讀 GET。
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 void、無勝方。無具資格原席；回應不得有訊息收據，隱藏寫入見風險。
- **必須不變**：原棋步、手數及兩席原最後在線時間。
- **預期 Red**：回應有成功收據，或首讀仍為 in_progress。
- **需求依據**：FR-010、FR-012、FR-013、FR-015；API 總則、sendMessage、listMessages；DB D2–D4。

#### C71 重啟共同恢復訊息與棋盤

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D2、D4／重啟、原席同步及讀取
- **意圖**：防止重啟只復原盤面或只復原聊天。
- **前置條件**：Fixture「兩則已確認訊息」，A、B 原最後同步 T0；保留同案資料庫。
- **輸入**：T+6 停 HTTP、T+10 啟動同庫；同一業務時刻用兩原席先後 POST sync，再各 GET /R/messages。
- **觀測通道**：啟動後首次同步前先讀 savedGame、moves、members；之後觀察兩席回應及兩份訊息清單。
- **預期輸出**：原 R、G、A、B、底格第一手、moveCount=1、輪到 B；同步後 playing。兩份清單序號 1、2，原暱稱及原文逐欄相同。
- **必須不變**：重啟前後的局、會籍、盤面與訊息清單；首讀仍保存原 T0。
- **預期 Red**：同步回一手但 GET 變成空陣列，或訊息仍在但首手遺失。
- **需求依據**：FR-011、FR-012、FR-015、SC-004、US3-1；API syncRoom、listMessages；DB D1–D4。

#### C63 雙方收送、原頁重整及房外隔離

- **類型**：Acceptance Journey
- **介面／seam**：F4、F2、F3／房內聊天與重整
- **意圖**：驗證原頁重整後保有房內訊息，房外頁面看不到。
- **前置條件**：環境「身分與先手」。兩原頁建立一手棋局，第三獨立頁 C 僅持 K。
- **輸入**：
  1. 小明輸入「你好」並傳送，確認後小華輸入「收到」並傳送。
  2. 小華重整原分頁，待原身分復原。
  3. 小美持房碼嘗試房內聊天入口或讀取該房。
- **觀測通道**：雙頁訊息清單與作者、兩頁盤面及回合、C 的可見訊息與拒絕提示。
- **預期輸出**：
  1. 兩頁依序顯示小明「你好」、小華「收到」，一手及輪替維持。
  2. 小華原席顯示相同兩則及同一手棋，輪替與小明一致。
  3. 小美看見該房 0 則訊息，若到達聊天限制頁則依 UI 呈現「僅房內玩家可讀取或傳送訊息」。
- **必須不變**：已確認的盤面、回合及兩則訊息的順序。
- **預期 Red**：重整後掉了一則，或 C 看見任一房內訊息。
- **需求依據**：FR-011、FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2；UI §3 O4、§4–5。

#### C69 含標記符號的訊息保持純文字

- **類型**：TDD Slice
- **介面／seam**：F4／傳送及聊天列
- **意圖**：防止聊天文字被當成標記渲染。
- **前置條件**：環境「身分與先手」，完成 C63 的雙頁房內前提。
- **輸入**：小明在聊天欄輸入 `<b>將軍</b>` 並傳送。
- **觀測通道**：小華頁面的訊息文字及其可見呈現。
- **預期輸出**：聊天列顯示小明及精確文字 `<b>將軍</b>`，標記字元可見。
- **必須不變**：前一則已確認訊息與棋盤。
- **預期 Red**：小華只看到被格式化的「將軍」，尖括號消失。
- **需求依據**：FR-014、US3-3；UI §5；API Message。
## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
|---|---|---|---|---|
| NFR-001 | 本機雙前景頁落子確認後 2 秒內同步 | NFR 驗證 | C27 | 以 4 局共 12 手量測真實更新；每一筆均需達標。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
|---|---|---|
| FR-001 建房與加入 | US1 | C01、C02、C11 |
| FR-002 席位上限及失效房碼 | US1 | C02、C03、C04、C05、C10 |
| FR-003 準備及唯一開局 | US1 | C07、C08、C11 |
| FR-004 棋盤回合一致及舊版保護 | US1 | C11、C12、C26、C27、C77 |
| FR-005 落子合法、重力及錯誤凍盤 | US1、US2 | C12–C17、C19、C35–C37、C41、C42、C48、C53、C61 |
| FR-006 連四、和局及終局鎖定 | US1 | C11、C20–C25、C34 |
| FR-007 等候離開清準備、釋位及關房 | US1 | C09、C10、C78 |
| FR-008 主動離開判認輸 | US2 | C32、C33、C43、C44、C49、C54、C61 |
| FR-009 5 秒暫離與鎖盤 | US2 | C35–C38、C48、C56 |
| FR-010 30 秒資格、裁定與不續期 | US2、US3 | C35–C59 中的時限、重啟與評估列，C62、C64、C68、C70、C79 |
| FR-011 原憑證恢復及不能接管 | US2、US3 | C31、C38–C40、C47、C51、C52、C59、C63、C71 |
| FR-012 訊息作者、排序及棋局隔離 | US3 | C45、C46、C50、C55、C63、C64、C68、C70、C71 |
| FR-013 房外、純空白及過長拒絕 | US3 | C63、C65–C67 |
| FR-014 純文字呈現 | US3 | C69 |
| FR-015 房、席、棋局與訊息保存 | US1–US3 | C01、C39–C57 中的保存列、C63、C64、C68、C70、C71、C76 |
| FR-016 原身分、並發與重送 | US1–US3 | C01、C02、C05、C06、C08、C09、C18、C19、C31–C34、C58、C60、C61、C67、C70、C72、C73、C78、C79 |
| FR-017 同機雙人和人機 | US1 | C28、C29 |
| FR-018 桌遊介面 | US1 | C30 |
| NFR-001 本機雙頁同步 | US1 | C27 |
| SC-001 七手直連四 | US1 | C11、C21 |
| SC-002 2 秒內雙頁同步 | US1 | C27 |
| SC-003 同一手同時提交只生效一次 | US1 | C18 |
| SC-004 同局恢復 | US2、US3 | C38、C39、C62（席位與棋局）；C63、C71（含訊息） |
| SC-005 房內可見、房外為零 | US3 | C63、C67 |
| US1-1／2／3／4 | US1 | C01、C02、C11 ／ C03–C05、C10 ／ C07、C08、C11 ／ C11、C12、C26、C27、C77 |
| US1-5／6／7／8 | US1 | C13–C17 ／ C11、C20–C25、C34 ／ C09、C10、C78 ／ C28–C30 |
| US2-1／2／3／4 | US2 | C32、C33、C61 ／ C35–C38 ／ C38、C39 ／ C38–C44、C47–C49、C51–C57 的到期列、C59、C62 |
| US3-1／2／3 | US3 | C63、C64、C71 ／ C63、C65–C67 ／ C69 |
| 跨故事驗收 1／2 | US1–US3 | C39、C63、C71、C76 ／ C05、C08、C18、C19、C31、C32、C33、C60、C61、C67、C70、C73 |

FR-002、FR-007、SC-003 的主要斷言依後端首讀驗證完整房滿、舊碼、釋位與併發保存，瀏覽器案例以實際流程與畫面為界。FR-014、FR-017、FR-018、NFR-001、SC-001、SC-002 只在瀏覽器完成對使用者的顯示、互動或計時斷言，後端端點無這些觀測。兩組共同覆蓋的需求各按本組公開觀測取證。

## 風險與未涵蓋

- **到期寫入歸因**。C40–C44、C47–C49、C51–C54、C59 保留 HTTP 整合及隔離 Store 驗證。Store 的 play、leave、sync 帶原 tokenHash 與相同時間條件；取證使用已宣告的唯讀查詢。服務有接受 authorization 的公開宣告，完整交易接線與排程隔離尚待實作驗證。領域 play、resign、evaluate、checkIn 可驗記憶體規則，無法證明原身分、收據及提交。addMove、createGame 只驗資料存取。assessRooms、背景排程與 POST sync 可能自行裁定，sync 還會續期，不能用作拒絕後首讀。C56、C57 的隔離 Store 能歸因已存終局；C56 未到期 B 資料列的保存 paused 狀態缺公開唯讀房況，可驗未判終局及時間未動。依研究 §3–4、API 總則及 [排程摘錄](project/reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java)。
- **聊天到期與雙過期取證**。C45、C46、C50、C55 以 HTTP 回應、Store 首讀棋局及有會籍 GET 取證。B4 缺等效的公開 Store 寫入，online context 有可能先由排程寫入結果；需能控制排程或辨認實際寫入來源，才能證明每次聊天命令的裁定歸因。C55 雙席過期後沒有具資格的觀察者；缺具名公開唯讀訊息入口，拒絕回應和作廢首讀無法排除隱藏的訊息寫入。DB D3、D4、API sendMessage、listMessages、研究 §3–4。
- **前端交付控制及可執行性**。C26/C77 依可交付的真回應測試，須由正式接線證明可控制新舊與異房回應順序；現有輸入未提供公開前端模組入口。畫面規劃所連的雛形及規格所連的需求、決策文件未隨工作目錄提供。現有參考宣告與測試配置尚不足以執行整體應用或確認時鐘/首手依賴確實接上。C29 僅驗人機模式與合法走棋，缺舊 AI 策略細節。C19 的 409 代碼優先級、Store 未公布的詳細拒絕回傳及未定 UI 文字以合約可確定的行為比較。
- **C74 部分提交**。既定選案不涵蓋受控中斷。缺可定位於棋步或訊息寫入之後、收據提交之前的公開失敗控制，不能由正常重播或跨重啟回讀推論該中斷點的原子性。DB D1、D2、D4；研究 §3。
- **C75 評估失敗後重試**。既定 C56/C57 保護正常評估效果。缺可定位於單房評估交易內的公開失敗控制，未驗證回滾後重試沿用原在線時間。plan 的定時評估段、DB D3。
