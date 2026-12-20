# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：[規格](spec.md)、[介面盤點](plan.md)、[研究 §1–4](research.md)、[技術堆疊](techstack.md)、[HTTP 合約](contracts/openapi.yaml)、[資料規劃](data/data-model.dbml)、[UI 規劃](ui/plan.md)。
- **不納入**：
- 規格 Out of Scope 排除對戰技能、公開配對、會員、排行榜、跨裝置接管、歷史清單、線上再戰與單方重開。所有 FR、NFR 與 SC 均列入。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 建立准入、行棋、基本同步與雙頁操作。 |
| 2 | US2 離線後在期限內續局 | US1 | 從已確認一手的原席與棋局開始。 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 沿用房內原席、棋局與跨重啟及逾時條件。 |

- US1 的 B3 案只使用基本同步與等候房離開；US2 驗證期限；US3 驗證 B4 的期限副作用。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | UI §3 O1、O5、§4–5 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | UI §2、§3 O2、§4–5 | US1 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | UI §3 O3、§4–5 | US2 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | UI §3 O4、§4–5 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | OpenAPI createRoom、joinRoom、markReady | US1 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | OpenAPI playMove、GameSnapshot | US1 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | OpenAPI syncRoom、leaveRoom、info.description | US1、US2 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | OpenAPI sendMessage、listMessages、info.description | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | DBML D1 與收據唯一鍵 | US1～US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | DBML D2 與落子主鍵 | US1、US2 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | DBML D3 與 last_seen_at | US2 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | DBML D4 與序號主鍵 | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、真 MySQL 8.4 Testcontainers、JaCoCo | `mvn -f connect-four/backend/pom.xml verify` |
| 瀏覽器 | F1、F2、F3、F4 | Playwright Chromium，接真 HTTP | `npm --prefix connect-four/frontend run test:e2e` |

B4/D4 由正式 HTTP 訊息操作與跨重啟讀回驗證；研究列出的 Store 宣告沒有公開聊天寫入入口。命令來源為 research.md §4。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| 公開 seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `OnlineRoomStore.registerRoom`、`joinRoom`、`ready`、`members` | D1 | 保存席位、最後一席競爭、重送造成多局 | HTTP Bearer 與錯誤對映 |
| `OnlineRoomStore.play`、`moves`、`savedGame` | D2 | 棋步、唯一結果、拒絕時裁定實際提交 | HTTP 呼叫是否走同一交易 |
| `OnlineRoomStore.leave`、`sync`、`assessRooms`、`members`、`savedGame` | D2、D3 | 入參角色資格、重連時間、真的提交與唯讀首讀 | HTTP 接線、UI 輪詢 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1 | 准入、準備、原收據與席位辨識 | UI 顯示 |
| `POST /api/online/rooms/{roomId}/moves` | B2 | 行棋規則、重送、錯誤與保存值 | 有排程時裁定寫入者 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3 | 真身分、同步與離房回應 | 有排程時裁定寫入者 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | 聊天讀寫資格、排序、重送、跨重啟復原 | 是否將標記解析成 UI 元素、排程是否先裁定 |
| 線上選單、等候、棋欄、重整、離房、聊天 | F1、F2、F3、F4 | 兩頁操作、等待重連、可見棋局及訊息 | 交易提交歸因及完整競態組合 |

能力依據為 [research.md §3–4](research.md) 與其引用的 Store、排程和測試環境宣告。正式入口待各案例落地；用獨立連線讀 `savedGame`、`moves` 及 `members` 可取證而不寫業務狀態。HTTP `sync` 可補寫裁定與續期，所以只能在首讀之後另驗可見行為。GET 訊息僅能為訊息清單取證。

## 測試資料與環境

### 環境

- **資料庫**：每案以獨立的空 MySQL 8.4 `connect_four_test` 套用遷移。跨重啟只重啟 HTTP，保留原資料庫、分頁與業務時間。依 research.md §3–4。
- **時間、先手與排程**：T0 是 `2026-12-13T00:00:00Z`；偏移秒數均從 T0 計。預設指定小明先手。直接 Store 連隔離資料庫、無 HTTP context 和背景排程，僅明列的動作可寫入。HTTP 整合啟用 online，注入業務時鐘，排程與時鐘實際接線須確認；凍結業務時間仍可能執行排程。瀏覽器時序案例隔離指定頁面、確認未有在途同步，再推進業務時間。
- **分頁**：小明、小華與小美各自獨立 Chromium 情境，測試服務使用 8194、5194。量測時兩頁前景連線且無額外延遲，以同一單調時間基準記錄確認成功至對手看到棋及新回合。
- **參數**：HTTP 用各原分頁的獨立 Bearer；n 號操作是輸入 UUID `00000000-0000-4000-8000-0000000000nn`。未指定的操作由 30 起依序分配；重送保留原值。Store 的 A、B、C 分別為小明、小華、小美之 32 位元組 tokenHash（每位元組 01、02、03），requestHash 各位元組用同一操作編號；Store 建房和席位使用事先提供的不同 UUID（房尾碼 1001、小明 1002、小華 1003、小美 1004，其餘字元與前述格式相同）。伺服器產生的房碼、房、棋局、會員及訊息識別取成功回應，後續操作依該值送出。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 一席 | 小明 A，K7M4PX | registerRoom 於 T0 建房，暱稱小明、操作 01、原摘要與環境指定識別。 | US1 DB-01 之後 |
| Store 雙席 | 小明、小華，T0 在線 | Store 一席，加上小華在 T0 用 B、操作 02、環境會員識別與 K7M4PX 呼叫 joinRoom。 | US1 DB-02 之後 |
| Store 空局 | 小明先手、雙方在線 T0 | Store 雙席；兩席分別以 03 和 04 於 T0 呼叫 ready，先手固定小明。 | US1 DB-03 之後 |
| Store 一手 | 小明底列第 1 欄，小華行棋 | Store 空局；小明以 play 送 A、操作 05、原摘要、第 1 手第 1 欄、T0。 | US1 DB-04 之後 |
| HTTP 一席 | 小明與原房碼 | 小明在 T0 POST /api/online/rooms，暱稱小明、操作 01。 | US1 BE-01 之後 |
| HTTP 雙席 | 小明、小華皆未準備 | HTTP 一席；小華使用原房碼與暱稱小華、操作 02 呼叫 POST /api/online/rooms/join。 | US1 BE-02 之後 |
| HTTP 空局 | 小明先手、雙方 T0 在線 | HTTP 雙席；依序在 T0 POST /api/online/rooms/{roomId}/ready，操作 03、04。 | US1 BE-06 之後 |
| HTTP 一手 | 小明底列第 1 欄，小華下第 2 手 | HTTP 空局；小明在 T0 POST /api/online/rooms/{roomId}/moves，操作 05、第 1 手第 1 欄。 | US1 BE-09 之後 |
| HTTP 終局 | 小明勝，七手直連四 | HTTP 空局，T0 交替落欄 1、2、1、2、1、2、1。 | US1 BE-19 之後 |
| 瀏覽器空局 | 兩個原分頁、空盤、小明先手 | 兩個乾淨首頁依 FE-01 前三步建房、加入、準備。 | US1 FE-01 之後 |
| Store 對手在線至 28 秒 | 小明在線 T0，小華在線 T0+28 秒，原棋步一手 | Store 一手；小華在 T0+4、8、12、16、20、24、28 秒各呼叫 sync(房識別, B, Clock)，小明無同步。 | US2 DB-05 之後 |
| Store 對手最後在線 10 秒 | 小明在線 T0，小華 T0+10 秒，原棋步一手 | Store 一手；小華於 T0+4、8、10 秒各呼叫 sync(房識別, B, Clock)，兩人其後均未同步。 | US2 DB-05 之後 |
| HTTP 對手在線至 28 秒 | 小明最後在線 T0，小華 T0+28 秒，原一手 | HTTP 一手；小華在 T0+4、8、12、16、20、24、28 秒用原 Bearer POST /api/online/rooms/{roomId}/sync，小明無同步。 | US2 BE-26 之後 |
| HTTP 對手最後在線 10 秒 | 小明最後在線 T0，小華 T0+10 秒，原一手 | HTTP 一手；小華在 T0+4、8、10 秒用原 Bearer POST /api/online/rooms/{roomId}/sync，其後雙方均無背景同步。 | US2 BE-26 之後 |
| HTTP 有訊息 | 原一手、已保存小明「你好」 | HTTP 一手；小明於 T0 POST /api/online/rooms/{roomId}/messages，操作 60 與文字「你好」。 | US3 BE-36 之後 |

各連四案例的欄序按重力重播並逐手驗算，只有最後一手首次形成指定方向；滿盤和局 42 手全程無連四，滿盤連四在第 42 手首次達成。小明 T0、小華 T0+28 秒時，第 30 秒小華在線 2 秒；小華 T0+10 秒時，第 30 秒小華已離線 20 秒，仍有 10 秒期限。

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

- 「相同」、「不變」均逐欄位與先前讀值比較；棋步及訊息的順序也納入。「恰好」限制項目及總數，成員以其會員識別比對。「無訊息」指零則且整份回應未揭露任何既有內容。
- 棋盤底列是落點列 1，快照陣列最後一列。期望的棋步用「手數、欄、列、座色」比對；保存棋步核對可讀的手數、欄和順序。可行棋輸出核對當前會員及下一手；已終局兩者均為 null。
- 時間均依 UTC 業務時鐘精確比較；「2 秒內」指在同一單調時間基準的差值不大於 2 秒。畫面提示比對可見文字，欄位可用性比對按鈕是否可操作。
- 拒絕後的棋局唯讀比較均讀 `savedGame`（棋局識別、結果、勝方）及 `moves`，同案有在線斷言時另讀 `members` 的最後在線時間。UI 或同步測試如需後續報到，先完成此次首讀。

### US1 與朋友從建房玩到終局

#### DB-01 建房席位實際保存

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.registerRoom`、`OnlineRoomStore.members`
- **意圖**：防止建房成功後保存不到原席。
- **前置條件**：環境「資料庫」「時間、先手與排程」「參數」。
- **輸入**：T0 呼叫 registerRoom，以環境房與小明識別、K7M4PX、暱稱小明、A、操作 01、原摘要。
- **觀測通道**：回傳及新連線 members(房識別)。
- **預期輸出**：恰好一席，小明的識別、暱稱與最後在線時間等於輸入。
- **必須不變**：無，原來沒有該房資料。
- **預期 Red**：建房成功但讀回空席。
- **需求依據**：FR-001、FR-015

#### DB-02 最後一席競爭

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.joinRoom`、`OnlineRoomStore.members`
- **意圖**：防止兩個訪客取得同一個空席。
- **前置條件**：Fixture「Store 一席」
- **輸入**：小華 B、操作 02 與小美 C、操作 03 同時以 K7M4PX 呼叫 joinRoom，各帶自己的會員識別、暱稱、摘要與 T0。
- **觀測通道**：兩筆回傳及獨立連線 members。
- **預期輸出**：恰好一筆取得席位，最終成員恰好小明與獲配人，兩席座色相異。
- **必須不變**：小明保留原席。
- **預期 Red**：兩筆取得席位。
- **需求依據**：FR-002、FR-016

#### DB-03 準備重送保持同一局

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.ready`、`OnlineRoomStore.savedGame`
- **意圖**：防止重送準備覆蓋棋局。
- **前置條件**：Fixture「Store 雙席」；小明於 T0 以 A、操作 03、原摘要及指定小明先手呼叫 ready。
- **輸入**：小華於 T0 用 B、操作 04、原摘要及指定小明先手呼叫 ready 並重送。
- **觀測通道**：兩次回傳及新連線 savedGame。
- **預期輸出**：兩個收據的棋局識別相同，保存讀回該局、先手小明、零棋步與 in_progress。
- **必須不變**：會員與房識別不變。
- **預期 Red**：重送產生不同棋局 ID。
- **需求依據**：FR-003、FR-015、FR-016

#### DB-04 重複落子只寫一手

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.moves`、`OnlineRoomStore.savedGame`
- **意圖**：防止同一落子重送追加兩手。
- **前置條件**：Fixture「Store 空局」
- **輸入**：同時兩次 play(房識別, A, 操作 05, 摘要 05, 棋局ID, 1, 1, T0)。
- **觀測通道**：命令回傳或拒絕，隨即用獨立連線讀 savedGame、moves、members。
- **預期輸出**：兩份回傳的原棋步收據一致，保存恰好第 1 手第 1 欄；下一手 2，輪小華。
- **必須不變**：局識別及先手不變，結果 in_progress。
- **預期 Red**：兩個不同棋步收據或多寫一手。
- **需求依據**：FR-005、FR-015、FR-016、SC-003

#### BE-01 建房重送取得原房原席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止相同建房命令分配第二個房間。
- **前置條件**：環境「資料庫」「時間、先手與排程」「參數」。
- **輸入**：小明送 {"operationId":"01","nickname":"小明"} 兩次。
- **觀測通道**：兩次回應。
- **預期輸出**：兩次 201；有房碼，waiting，恰好小明一席，回應收據、房碼、房與會員識別相同。
- **必須不變**：無，原來沒有該房資料。
- **預期 Red**：重送回另一房碼。
- **需求依據**：FR-001、FR-016、US1-1

#### BE-02 同房加入重送原席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止加入重送多配一席。
- **前置條件**：Fixture「HTTP 一席」
- **輸入**：小華送 {"operationId":"02","code":原房碼,"nickname":"小華"} 兩次。
- **觀測通道**：兩次回應與 members。
- **預期輸出**：皆 201，同一收據及房；恰好小明和小華各一席，小華座位識別等於首次加入。
- **必須不變**：小明原席不變。
- **預期 Red**：重送多一席或改會員識別。
- **需求依據**：FR-001、FR-002、FR-016、US1-1

#### BE-03 拒絕 ROOM_FULL

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止非法准入分配座位。
- **前置條件**：Fixture「HTTP 雙席」
- **輸入**：小美送操作 06、暱稱小美、房碼 原雙席房碼。
- **觀測通道**：HTTP 回應與有房時的 members。
- **預期輸出**：409，ROOM_FULL，無房內快照。
- **必須不變**：既有席位不變；空庫案例無既有房。
- **預期 Red**：回 201 並配給小美座位。
- **需求依據**：FR-002、US1-2

#### BE-04 拒絕 ROOM_NOT_FOUND

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止非法准入分配座位。
- **前置條件**：環境「資料庫」「時間、先手與排程」「參數」。
- **輸入**：小美送操作 06、暱稱小美、房碼 K7M4PX。
- **觀測通道**：HTTP 回應與有房時的 members。
- **預期輸出**：404，ROOM_NOT_FOUND，無房內快照。
- **必須不變**：既有席位不變；空庫案例無既有房。
- **預期 Red**：回 201 並配給小美座位。
- **需求依據**：FR-002、US1-2

#### BE-05 原席同步讀回

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止同步把同一席位回給雙方。
- **前置條件**：Fixture「HTTP 雙席」
- **輸入**：T0 原憑證各送一次無 body 同步。
- **觀測通道**：兩筆回應。
- **預期輸出**：皆 200，同一房碼和房識別；youMemberId 各為自己的原識別。
- **必須不變**：保持 waiting、雙方未準備、game 為 null。
- **預期 Red**：兩個 youMemberId 都是同一人。
- **需求依據**：FR-001、FR-015、US1-1

#### BE-06 雙方準備只開同一空局

- **類型**：TDD Slice
- **介面／seam**：B1、B3／`POST /api/online/rooms/{roomId}/ready`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止並送或重複準備產生第二局。
- **前置條件**：Fixture「HTTP 雙席」；各用獨立房分別指定小明與小華先手。
- **輸入**：小明送操作 03 並先看等候回應；小華同時重複送操作 04 兩次，雙方於 T0 同步。
- **觀測通道**：準備及兩份同步回應。
- **預期輸出**：一人準備時 game 為 null；小華相同收據；雙方同一開局棋局 ID、42 格皆 null、moveCount=0、turnNumber=1，雙方 firstMemberId/currentMemberId 均為該房指定先手。
- **必須不變**：房碼與會員原席不變。
- **預期 Red**：重送改棋局識別，或兩頁讀到不同先手。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-07 等候房釋位清除準備

- **類型**：TDD Slice
- **介面／seam**：B1、B3／`POST /api/online/rooms/{roomId}/ready`、`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/join`
- **意圖**：防止離開後保留原準備。
- **前置條件**：Fixture「HTTP 雙席」；小明操作 03 準備。
- **輸入**：小華送離開操作 10 並重送；小明同步後小美以原碼與暱稱小美、操作 11 加入。
- **觀測通道**：離開、同步、加入回應。
- **預期輸出**：離開 200，重送同收據且 room 為 null；同步只見未準備的小明；小美加入 201，雙方未準備、無棋局。
- **必須不變**：小明的房識別、房碼與座位相同。
- **預期 Red**：小明在補位前仍是 ready。
- **需求依據**：FR-007、FR-016、US1-7

#### BE-08 最後離房使原碼失效

- **類型**：TDD Slice
- **介面／seam**：B1、B3／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止已閉房被舊碼加入。
- **前置條件**：Fixture「HTTP 一席」
- **輸入**：小明操作 10 離開；小美操作 11 以同一碼加入，暱稱小美。
- **觀測通道**：兩個 HTTP 回應。
- **預期輸出**：離開 200；加入 404 ROOM_NOT_FOUND。
- **必須不變**：無，最後一人離開。
- **預期 Red**：小美成功加入。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-09 確認落點與下一手

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止落子已確認而對手看到不同回合。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：小明送 `{"operationId":"5","gameId":棋局ID,"turnNumber":1,"columnNumber":1}`。小華於 T0 同步。
- **觀測通道**：落子及同步回應，唯讀棋步。
- **預期輸出**：兩份回應 200，恰好小明座色底列第 1 欄一顆；手數 1，下一手為 2 且小華行棋；唯讀保存第 1 手第 1 欄。
- **必須不變**：局識別及先手不變，結果 in_progress。
- **預期 Red**：對手仍見空盤或落點不在底列。
- **需求依據**：FR-004、FR-005、FR-015、US1-4

#### BE-10 並送原 HTTP 落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止重送原落子讓回合多走一次。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：同時兩次 小明送 `{"operationId":"20","gameId":棋局ID,"turnNumber":1,"columnNumber":1}`。
- **觀測通道**：HTTP 回應，隨即用獨立連線讀 savedGame、moves、members；期間沒有其他同步。
- **預期輸出**：兩次 200，收據相同，保存一手且下一手 2、輪小華。
- **必須不變**：棋局 ID、先手及結果不變。
- **預期 Red**：保存兩手或回合超前。
- **需求依據**：FR-016、SC-003

#### BE-11 非當前玩家落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止無效的非當前玩家落子被接受。
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小明送 `{"operationId":"20","gameId":棋局ID,"turnNumber":2,"columnNumber":1}`。
- **觀測通道**：HTTP 回應，隨即用獨立連線讀 savedGame、moves、members；期間沒有其他同步。
- **預期輸出**：409，WRONG_TURN。
- **必須不變**：唯讀讀回的棋局識別、棋步、結果及勝方不變。
- **預期 Red**：回 200 或保存棋步遭改動。
- **需求依據**：FR-005、US1-5

#### BE-12 錯誤手數落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止無效的錯誤手數落子被接受。
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小華送 `{"operationId":"20","gameId":棋局ID,"turnNumber":1,"columnNumber":1}`。
- **觀測通道**：HTTP 回應，隨即用獨立連線讀 savedGame、moves、members；期間沒有其他同步。
- **預期輸出**：409，STALE_TURN。
- **必須不變**：唯讀讀回的棋局識別、棋步、結果及勝方不變。
- **預期 Red**：回 200 或保存棋步遭改動。
- **需求依據**：FR-005、US1-5

#### BE-13 已滿欄落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止無效的已滿欄落子被接受。
- **前置條件**：Fixture「HTTP 空局」；T0 交替在第 3 欄落前 6 手。
- **輸入**：小明送 `{"operationId":"20","gameId":棋局ID,"turnNumber":7,"columnNumber":3}`。
- **觀測通道**：HTTP 回應，隨即用獨立連線讀 savedGame、moves、members；期間沒有其他同步。
- **預期輸出**：409，COLUMN_FULL。
- **必須不變**：唯讀讀回的棋局識別、棋步、結果及勝方不變。
- **預期 Red**：回 200 或保存棋步遭改動。
- **需求依據**：FR-005、US1-5

#### BE-14 越界下限落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止無效的越界下限落子被接受。
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小華送 `{"operationId":"20","gameId":棋局ID,"turnNumber":2,"columnNumber":0}`。
- **觀測通道**：HTTP 回應，隨即用獨立連線讀 savedGame、moves、members；期間沒有其他同步。
- **預期輸出**：400，INVALID_COLUMN。
- **必須不變**：唯讀讀回的棋局識別、棋步、結果及勝方不變。
- **預期 Red**：回 200 或保存棋步遭改動。
- **需求依據**：FR-005、US1-5

#### BE-15 越界上限落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止無效的越界上限落子被接受。
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小華送 `{"operationId":"20","gameId":棋局ID,"turnNumber":2,"columnNumber":8}`。
- **觀測通道**：HTTP 回應，隨即用獨立連線讀 savedGame、moves、members；期間沒有其他同步。
- **預期輸出**：400，INVALID_COLUMN。
- **必須不變**：唯讀讀回的棋局識別、棋步、結果及勝方不變。
- **預期 Red**：回 200 或保存棋步遭改動。
- **需求依據**：FR-005、US1-5

#### BE-16 房外請求落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止無效的房外請求落子被接受。
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小美送 `{"operationId":"20","gameId":棋局ID,"turnNumber":2,"columnNumber":1}`。
- **觀測通道**：HTTP 回應，隨即用獨立連線讀 savedGame、moves、members；期間沒有其他同步。
- **預期輸出**：403，ROOM_FORBIDDEN。
- **必須不變**：唯讀讀回的棋局識別、棋步、結果及勝方不變。
- **預期 Red**：回 200 或保存棋步遭改動。
- **需求依據**：FR-016

#### BE-17 原操作識別改欄落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止無效的原操作識別改欄落子被接受。
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小明送 `{"operationId":"5","gameId":棋局ID,"turnNumber":1,"columnNumber":2}`。
- **觀測通道**：HTTP 回應，隨即用獨立連線讀 savedGame、moves、members；期間沒有其他同步。
- **預期輸出**：409，OPERATION_CONFLICT。
- **必須不變**：唯讀讀回的棋局識別、棋步、結果及勝方不變。
- **預期 Red**：回 200 或保存棋步遭改動。
- **需求依據**：FR-016

#### BE-18 橫向終局

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止未保存橫向的正確終局。
- **前置條件**：Fixture「HTTP 空局」；T0 交替依此欄序落前 32 手：1、2、6、7、3、7、5、5、7、7、5、5、2、4、4、5、1、5、4、6、1、1、2、7、4、7、2、4、4、3、1、1。
- **輸入**：小明送 `{"operationId":"20","gameId":棋局ID,"turnNumber":33,"columnNumber":6}`。 首次讀回保存值後，兩位原席各同步一次。
- **觀測通道**：HTTP 回應，隨即用獨立連線讀 savedGame、moves、members；期間沒有其他同步。 再比較兩份同步。
- **預期輸出**：200，保存及雙方快照均為 connect_four，勝方 小明會員識別；快照 finished，moveCount 為 33，currentMemberId 和 turnNumber 為 null。
- **必須不變**：前面所有棋步與識別不變。
- **預期 Red**：快照或保存值呈現其他結果，或出現下一手。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-19 直向終局

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止未保存直向的正確終局。
- **前置條件**：Fixture「HTTP 空局」；T0 交替依此欄序落前 6 手：1、2、1、2、1、2。
- **輸入**：小明送 `{"operationId":"20","gameId":棋局ID,"turnNumber":7,"columnNumber":1}`。 首次讀回保存值後，兩位原席各同步一次。
- **觀測通道**：HTTP 回應，隨即用獨立連線讀 savedGame、moves、members；期間沒有其他同步。 再比較兩份同步。
- **預期輸出**：200，保存及雙方快照均為 connect_four，勝方 小明會員識別；快照 finished，moveCount 為 7，currentMemberId 和 turnNumber 為 null。
- **必須不變**：前面所有棋步與識別不變。
- **預期 Red**：快照或保存值呈現其他結果，或出現下一手。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-20 右上斜向終局

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止未保存右上斜向的正確終局。
- **前置條件**：Fixture「HTTP 空局」；T0 交替依此欄序落前 38 手：7、6、4、1、1、6、3、5、1、6、4、4、2、1、6、3、7、2、4、4、1、6、2、2、4、1、2、3、5、6、7、7、3、7、7、2、3、3。
- **輸入**：小明送 `{"operationId":"20","gameId":棋局ID,"turnNumber":39,"columnNumber":5}`。 首次讀回保存值後，兩位原席各同步一次。
- **觀測通道**：HTTP 回應，隨即用獨立連線讀 savedGame、moves、members；期間沒有其他同步。 再比較兩份同步。
- **預期輸出**：200，保存及雙方快照均為 connect_four，勝方 小明會員識別；快照 finished，moveCount 為 39，currentMemberId 和 turnNumber 為 null。
- **必須不變**：前面所有棋步與識別不變。
- **預期 Red**：快照或保存值呈現其他結果，或出現下一手。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-21 右下斜向終局

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止未保存右下斜向的正確終局。
- **前置條件**：Fixture「HTTP 空局」；T0 交替依此欄序落前 38 手：6、6、7、5、1、5、1、3、3、4、5、3、3、5、7、7、1、3、7、6、7、7、3、1、4、1、2、5、4、5、4、2、1、6、6、6、2、2。
- **輸入**：小明送 `{"operationId":"20","gameId":棋局ID,"turnNumber":39,"columnNumber":2}`。 首次讀回保存值後，兩位原席各同步一次。
- **觀測通道**：HTTP 回應，隨即用獨立連線讀 savedGame、moves、members；期間沒有其他同步。 再比較兩份同步。
- **預期輸出**：200，保存及雙方快照均為 connect_four，勝方 小明會員識別；快照 finished，moveCount 為 39，currentMemberId 和 turnNumber 為 null。
- **必須不變**：前面所有棋步與識別不變。
- **預期 Red**：快照或保存值呈現其他結果，或出現下一手。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-22 滿盤和局終局

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止未保存滿盤和局的正確終局。
- **前置條件**：Fixture「HTTP 空局」；T0 交替依此欄序落前 41 手：4、2、4、3、2、1、6、5、4、5、3、1、3、6、7、7、5、4、1、6、1、7、5、2、3、4、6、3、3、2、7、7、1、6、4、7、5、5、6、2、2。
- **輸入**：小華送 `{"operationId":"20","gameId":棋局ID,"turnNumber":42,"columnNumber":1}`。 首次讀回保存值後，兩位原席各同步一次。
- **觀測通道**：HTTP 回應，隨即用獨立連線讀 savedGame、moves、members；期間沒有其他同步。 再比較兩份同步。
- **預期輸出**：200，保存及雙方快照均為 draw，勝方 null；快照 finished，moveCount 為 42，currentMemberId 和 turnNumber 為 null。
- **必須不變**：前面所有棋步與識別不變。
- **預期 Red**：快照或保存值呈現其他結果，或出現下一手。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-23 滿盤連四終局

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止未保存滿盤連四的正確終局。
- **前置條件**：Fixture「HTTP 空局」；T0 交替依此欄序落前 41 手：5、7、2、2、1、6、5、4、2、6、6、1、5、3、3、4、2、2、2、3、1、4、4、5、6、7、4、7、7、3、6、7、5、1、5、4、1、3、7、6、1。
- **輸入**：小華送 `{"operationId":"20","gameId":棋局ID,"turnNumber":42,"columnNumber":3}`。 首次讀回保存值後，兩位原席各同步一次。
- **觀測通道**：HTTP 回應，隨即用獨立連線讀 savedGame、moves、members；期間沒有其他同步。 再比較兩份同步。
- **預期輸出**：200，保存及雙方快照均為 connect_four，勝方 小華會員識別；快照 finished，moveCount 為 42，currentMemberId 和 turnNumber 為 null。
- **必須不變**：前面所有棋步與識別不變。
- **預期 Red**：快照或保存值呈現其他結果，或出現下一手。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-24 終局不能加第 8 手

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止終局仍允許行棋。
- **前置條件**：Fixture「HTTP 終局」
- **輸入**：小華送 `{"operationId":"20","gameId":棋局ID,"turnNumber":8,"columnNumber":2}`。
- **觀測通道**：HTTP 回應，隨即用獨立連線讀 savedGame、moves、members；期間沒有其他同步。
- **預期輸出**：409，GAME_FINISHED。
- **必須不變**：唯讀讀回的棋局識別、棋步、結果及勝方不變。
- **預期 Red**：HTTP 確認第 8 手，或唯讀多第 8 手。
- **需求依據**：FR-005、FR-016、US1-5

#### FE-01 兩頁從建房到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／線上雙人、準備、棋盤欄
- **意圖**：防止雙頁完整對局停在終局前。
- **前置條件**：環境「分頁」「時間、先手與排程」，兩個獨立首頁。
- **輸入**：
  1. 小明點「線上雙人」，輸入暱稱小明後點「建立房間」。
  2. 小華同一模式輸入暱稱小華與小明畫面顯示的房碼後點「加入房間」。
  3. 兩人分別點「準備」。
  4. 交替點欄 1、2、1、2、1、2，各手確認並由對手看見後再下下一手。
  5. 小明點欄 1，提交第 7 手。
- **觀測通道**：兩個頁面及前六手落子確認時間與對手呈現時間。
- **預期輸出**：
  1. 小明看到生成房碼、原席及「等待朋友加入」。
  2. 雙方看到同房碼與小明、小華各自座位。
  3. 雙方看到一局空盤；小明「輪到你了」，小華「等待對手落子」。
  4. 兩頁每手有同一棋與手數，只有當前玩家可下；每手從成功確認起 2 秒內對手看到該棋及新回合。
  5. 雙方看到「小明獲勝」、手數 7、欄 1 四顆小明色與欄 2 三顆小華色，棋欄皆停用。
- **必須不變**：同房碼及原座位保留。
- **預期 Red**：有一頁第 7 手仍可落子，或雙方勝方不同。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到舊狀態不得回盤

- **類型**：TDD Slice
- **介面／seam**：F2、B3／同房同步快照與棋盤
- **意圖**：防止低 revision 快照覆寫高 revision。
- **前置條件**：Fixture「瀏覽器空局」；保留一筆尚未交付的小華第 0 手同步回應。
- **輸入**：小明點欄 1；先向小華頁交付真實的較高 revision 第 1 手，再交付較低 revision 第 0 手。
- **觀測通道**：兩筆快照與交付次序、棋欄、手數、回合提示。
- **預期輸出**：先交付 revision 較高；最後小華仍看第 1 手、小明棋在第 1 欄底、「輪到你了」。
- **必須不變**：原房碼及席位不變。
- **預期 Red**：舊回應交付後畫面退回空盤。
- **需求依據**：FR-004、US1-4

#### FE-03 保留既有對戰入口

- **類型**：TDD Slice
- **介面／seam**：F1／同機雙人及人機對戰
- **意圖**：防止線上入口阻斷既有模式行棋。
- **前置條件**：環境「分頁」，每種模式各開首頁。
- **輸入**：進「同機雙人」點欄 1、2；進「人機對戰」點玩家的第 1 欄。
- **觀測通道**：棋盤、顏色及各回合欄位可用性。
- **預期輸出**：同機兩色依序落底列；人機棋盤玩家落子後電腦行棋期間停用輸入，電腦完成後交回玩家。
- **必須不變**：無，各模式棋盤新建。
- **預期 Red**：任一模式無法完成玩家行棋。
- **需求依據**：FR-017、US1-8

#### FE-04 線上棋盤配色與字體

- **類型**：TDD Slice
- **介面／seam**：F1、F2／座位及棋盤
- **意圖**：防止錯用棋盤的視覺樣式。
- **前置條件**：Fixture「瀏覽器空局」
- **輸入**：兩人分別在欄 1、2 各落一棋。
- **觀測通道**：畫面背景、棋子、可讀名稱與瀏覽器 CSS。
- **預期輸出**：深藍背景 #0B1630，兩色 #F76472 及 #FFD15C，字體順序 system-ui、-apple-system、BlinkMacSystemFont、sans-serif，座位及棋子可讀。
- **必須不變**：原席與房碼不變。
- **預期 Red**：兩色相同，或未使用指定背景或字體。
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局

#### DB-05 同步在門檻內只續期呼叫席

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.members`、`OnlineRoomStore.savedGame`
- **意圖**：防止續期寫到別的席位。
- **前置條件**：Fixture「Store 一手」
- **輸入**：T0+4.999999 秒，小華以 B 呼叫 sync(房識別, B, Clock)，無其他操作。
- **觀測通道**：命令回傳或拒絕，隨即用獨立連線讀 savedGame、moves、members。
- **預期輸出**：小華最後在線時間為 T0+4.999999 秒，小明為 T0；快照 playing 且輪小華第 2 手。
- **必須不變**：唯讀讀回的棋局識別、棋步、結果及勝方不變。
- **預期 Red**：小明的最後在線也更新，或小華未更新。
- **需求依據**：FR-009、FR-010、FR-015

#### DB-06 五秒暫停阻止當前者落子

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止棋局暫離後當前者仍能寫入。
- **前置條件**：Fixture「Store 一手」；小華在 T0+4 秒同步，小明無同步。
- **輸入**：T0+5 秒，小華用 B、操作 20 及原摘要，play(房識別, B, 操作 20, 摘要, 棋局ID, 2, 1, T0+5 秒)。
- **觀測通道**：命令回傳或拒絕，隨即用獨立連線讀 savedGame、moves、members。
- **預期輸出**：落子被暫停條件拒絕；保存一手、結果 in_progress。
- **必須不變**：唯讀讀回的棋局識別、棋步、結果及勝方不變。 兩人最後在線仍是 T0、T0+4 秒。
- **預期 Red**：保存第 2 手或小華最後在線變成 T0+5 秒。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### DB-07 五秒前合法落子不構成同步

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止合法落子讓玩家最後在線續期。
- **前置條件**：Fixture「Store 一手」
- **輸入**：小華於 T0+4.999999 秒 play，輸入 B、操作 20、原摘要、第 2 手第 1 欄。
- **觀測通道**：命令回傳或拒絕，隨即用獨立連線讀 savedGame、moves、members。
- **預期輸出**：落子成功，第 2 手在第 1 欄第 2 列，兩人的最後在線仍是 T0。
- **必須不變**：第 1 手及結果 in_progress 不變。
- **預期 Red**：棋步正確但小華在線時間更新。
- **需求依據**：FR-005、FR-009、FR-010

#### DB-08 到期前最後一微秒可續局

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.members`、`OnlineRoomStore.savedGame`
- **意圖**：防止提前把原玩家當作逾期。
- **前置條件**：Fixture「Store 對手在線至 28 秒」
- **輸入**：T0+29.999999 秒，原席小明以 A 呼叫 sync。
- **觀測通道**：命令回傳或拒絕，隨即用獨立連線讀 savedGame、moves、members。
- **預期輸出**：playing；小明最後在線更新成 T0+29.999999 秒，棋步一手且仍小華行棋。
- **必須不變**：唯讀讀回的棋局識別、棋步、結果及勝方不變。 小華的最後在線仍是 T0+28 秒。
- **預期 Red**：小明未恢復、棋局變逾時。
- **需求依據**：FR-010、FR-011、US2-3

#### DB-09 對手在線時到期的當前者落子先裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.members`
- **意圖**：防止到期後未依原前提保存應有狀態。
- **前置條件**：Fixture「Store 對手在線至 28 秒」
- **輸入**：T0+30 秒呼叫 play(房識別, B, 20, 摘要20, 棋局ID, 2, 1, Clock 的目前時間)，前置後至此次輸入前無其他寫入。
- **觀測通道**：命令回傳或拒絕，隨即用獨立連線讀 savedGame、moves、members。
- **預期輸出**：拒絕第 2 手；首讀已保存 timeout，勝方小華。
- **必須不變**：既有棋步、先手與兩個最後在線時間不變。
- **預期 Red**：拒絕正確但保存仍 in_progress；同步本可補上此結果。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-10 到期席本來輪到時落子先裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.members`
- **意圖**：防止到期後未依原前提保存應有狀態。
- **前置條件**：Fixture「Store 對手在線至 28 秒」；建立此 Fixture 時，在 T0 的初始一手後小華於 T0 合法落第 2 手第 2 欄，再依相同秒數同步，故此案有兩手且原輪小明。
- **輸入**：T0+30 秒呼叫 play(房識別, A, 20, 摘要20, 棋局ID, 3, 1, Clock 的目前時間)，前置後至此次輸入前無其他寫入。
- **觀測通道**：命令回傳或拒絕，隨即用獨立連線讀 savedGame、moves、members。
- **預期輸出**：拒絕第 3 手；首讀 timeout，勝方小華。
- **必須不變**：既有棋步、先手與兩個最後在線時間不變。
- **預期 Red**：拒絕原席但保存仍 in_progress。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-11 逾期且對手仍可返回的當前席落子拒絕

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.members`
- **意圖**：防止到期後未依原前提保存應有狀態。
- **前置條件**：Fixture「Store 對手最後在線 10 秒」；建立此 Fixture 時，在 T0 小華先合法落第 2 手第 2 欄，再依原定秒數同步，故有兩手且輪小明。
- **輸入**：T0+30 秒呼叫 play(房識別, A, 20, 摘要20, 棋局ID, 3, 1, Clock 的目前時間)，前置後至此次輸入前無其他寫入。
- **觀測通道**：命令回傳或拒絕，隨即用獨立連線讀 savedGame、moves、members。
- **預期輸出**：到期原席被拒絕；保存原兩手與 in_progress、無勝方。
- **必須不變**：既有棋步、先手與兩個最後在線時間不變。
- **預期 Red**：給出勝方、續期或接受落子。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-12 對手已到期且當前者仍離線時拒絕落子

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.members`
- **意圖**：防止到期後未依原前提保存應有狀態。
- **前置條件**：Fixture「Store 對手最後在線 10 秒」
- **輸入**：T0+30 秒呼叫 play(房識別, B, 20, 摘要20, 棋局ID, 2, 1, Clock 的目前時間)，前置後至此次輸入前無其他寫入。
- **觀測通道**：命令回傳或拒絕，隨即用獨立連線讀 savedGame、moves、members。
- **預期輸出**：拒絕第 2 手，回傳暫停拒絕；保存結果仍 in_progress，勝方為空。
- **必須不變**：既有棋步、先手與兩個最後在線時間不變。
- **預期 Red**：落子被接受，或保存 timeout 勝方小華。
- **需求依據**：FR-009、FR-010、US2-4

#### DB-13 到期席離房遭拒但保存逾時

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.members`
- **意圖**：防止到期後未依原前提保存應有狀態。
- **前置條件**：Fixture「Store 對手在線至 28 秒」
- **輸入**：T0+30 秒呼叫 leave(房識別, A, 20, 摘要20, Clock)，前置後至此次輸入前無其他寫入。
- **觀測通道**：命令回傳或拒絕，隨即用獨立連線讀 savedGame、moves、members。
- **預期輸出**：拒絕離開；首讀 timeout，勝方小華，成員仍在原席。
- **必須不變**：既有棋步、先手與兩個最後在線時間不變。
- **預期 Red**：看見拒絕但首讀仍 in_progress，或誤寫 resignation。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-14 仍在線對手離房前先固定逾時勝方

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.members`
- **意圖**：防止到期後未依原前提保存應有狀態。
- **前置條件**：Fixture「Store 對手在線至 28 秒」
- **輸入**：T0+30 秒呼叫 leave(房識別, B, 20, 摘要20, Clock)，前置後至此次輸入前無其他寫入。
- **觀測通道**：命令回傳或拒絕，隨即用獨立連線讀 savedGame、moves、members。
- **預期輸出**：小華成功離開；首讀 timeout，勝方仍是小華，小華已釋席。
- **必須不變**：既有棋步與先手不變；原小明最後在線仍是 T0。
- **預期 Red**：結果 resignation 且勝方小明，或小華無法在裁定後離開。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DB-15 逾期離房且對手仍離線時保留等待

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.members`
- **意圖**：防止到期後未依原前提保存應有狀態。
- **前置條件**：Fixture「Store 對手最後在線 10 秒」
- **輸入**：T0+30 秒呼叫 leave(房識別, A, 20, 摘要20, Clock)，前置後至此次輸入前無其他寫入。
- **觀測通道**：命令回傳或拒絕，隨即用獨立連線讀 savedGame、moves、members。
- **預期輸出**：逾期席位的離開被拒絕；原席保留，已保存結果仍 in_progress、勝方為空。
- **必須不變**：既有棋步、先手與兩個最後在線時間不變。
- **預期 Red**：離房被當成認輸、續期或改判逾時勝負。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-16 仍合資格者在暫停局可認輸

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.members`
- **意圖**：防止合法認輸拒絕於暫停棋局。
- **前置條件**：Fixture「Store 對手最後在線 10 秒」
- **輸入**：T0+15 秒，小華以 B、操作 20、原摘要呼叫 leave(房識別, B, 操作 20, 摘要, Clock)，小明最後在線 T0，兩人均未到期。
- **觀測通道**：命令回傳或拒絕，隨即用獨立連線讀 savedGame、moves、members。
- **預期輸出**：成功離房；首讀 resignation，勝方小明，原棋步一手，小華釋席。
- **必須不變**：原小明組成的原席與最後在線 T0 不變。
- **預期 Red**：保存的是 in_progress，或小華被認作逾時。
- **需求依據**：FR-008、FR-010、US2-1

#### DB-17 到期原席歸來只讀等待狀態

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.members`
- **意圖**：防止到期後未依原前提保存應有狀態。
- **前置條件**：Fixture「Store 對手最後在線 10 秒」
- **輸入**：T0+30 秒呼叫 sync(房識別, A, Clock)，前置後至此次輸入前無其他寫入。
- **觀測通道**：命令回傳或拒絕，隨即用獨立連線讀 savedGame、moves、members。
- **預期輸出**：回傳 paused、已保存結果 in_progress、勝方為空；小明仍逾期，小華仍有期限。
- **必須不變**：既有棋步、先手與兩個最後在線時間不變。
- **預期 Red**：小明最後在線被續期，或返回造成 timeout / void。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-18 兩席錯開到期先等待再作廢

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.assessRooms`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.members`
- **意圖**：防止到期後未依原前提保存應有狀態。
- **前置條件**：Fixture「Store 對手最後在線 10 秒」；先在 T0+30 秒評估並以 savedGame 確認仍 in_progress，期間雙方均沒有同步。
- **輸入**：T0+40 秒呼叫 assessRooms(Clock)，前置後至此次輸入前無其他寫入。
- **觀測通道**：命令回傳或拒絕，隨即用獨立連線讀 savedGame、moves、members。
- **預期輸出**：小明逾期且小華離線時原局尚未裁定；第 40 秒首次手動評估保存 void 且勝方為空。
- **必須不變**：既有棋步、先手與兩個最後在線時間不變。
- **預期 Red**：仍是 in_progress 或頒給任一方勝利。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-19 未到期對手返回即勝

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.members`
- **意圖**：防止到期後未依原前提保存應有狀態。
- **前置條件**：Fixture「Store 對手最後在線 10 秒」
- **輸入**：T0+30 秒呼叫 sync(房識別, B, Clock)，前置後至此次輸入前無其他寫入。
- **觀測通道**：命令回傳或拒絕，隨即用獨立連線讀 savedGame、moves、members。
- **預期輸出**：回傳 finished，首讀保存 timeout 且小華勝；只有小華續期。
- **必須不變**：既有棋步、先手、小明在線時間 T0 不變。
- **預期 Red**：返回後仍為 paused，或小明在線時間被更新。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-20 無請求時定時評估保存應有逾時

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.assessRooms`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.members`
- **意圖**：防止到期後未依原前提保存應有狀態。
- **前置條件**：Fixture「Store 對手在線至 28 秒」
- **輸入**：T0+30 秒呼叫 assessRooms(Clock)，前置後至此次輸入前無其他寫入。
- **觀測通道**：命令回傳或拒絕，隨即用獨立連線讀 savedGame、moves、members。
- **預期輸出**：首讀已保存 timeout 且小華獲勝。
- **必須不變**：既有棋步、先手與兩個最後在線時間不變。
- **預期 Red**：未有 sync 時 savedGame 一直是 in_progress。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-21 兩席均到期時同步保存作廢

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.members`
- **意圖**：防止到期後未依原前提保存應有狀態。
- **前置條件**：Fixture「Store 一手」
- **輸入**：T0+30 秒呼叫 sync(房識別, A, Clock)，前置後至此次輸入前無其他寫入。
- **觀測通道**：命令回傳或拒絕，隨即用獨立連線讀 savedGame、moves、members。
- **預期輸出**：回傳 finished，首讀保存 void，勝方為空。
- **必須不變**：既有棋步、先手與兩個最後在線時間不變。
- **預期 Red**：過期席續期或保存 timeout。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-22 終局後定時評估與同步不可翻案

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.assessRooms`、`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame`
- **意圖**：防止終局被下一輪期限改寫。
- **前置條件**：Fixture「Store 對手在線至 28 秒」；在 T0+30 秒先 assessRooms，確認保存 timeout、小華勝。
- **輸入**：T0+58 秒，先 assessRooms，唯讀取證後再由原席小明以 A 同步並再取證。
- **觀測通道**：命令回傳或拒絕，隨即用獨立連線讀 savedGame、moves、members。
- **預期輸出**：兩次首讀均保存 timeout、小華勝；同步回傳同一終局。
- **必須不變**：唯讀讀回的棋局識別、棋步、結果及勝方不變。 小明最後在線仍 T0。
- **預期 Red**：後續把 timeout 改為 void。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-25 HTTP 對局離開認輸且可重播收據

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止認輸未提交為對手勝利。
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：T0+1 秒小明以操作 21 離開，首讀後重送相同請求。
- **觀測通道**：HTTP 回應，隨即用獨立連線讀 savedGame、moves、members；期間沒有其他同步。 再讀重送回應。
- **預期輸出**：首次 200 且首讀 resignation、小華勝；重送 200 回相同收據且 room 為 null。
- **必須不變**：保存原棋步及小華原席，最後在線維持 T0。
- **預期 Red**：首次回 200 但仍 in_progress，或重送變成不同勝方。
- **需求依據**：FR-008、FR-010、FR-016、US2-1

#### BE-26 HTTP 到達五秒拒絕仍在線當前者

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止暫離後仍接受在線者落子。
- **前置條件**：Fixture「HTTP 一手」；T0+4 秒只有小華同步，隨後雙方無輪詢。
- **輸入**：小華送 `{"operationId":"20","gameId":棋局ID,"turnNumber":2,"columnNumber":1}`。 於 T0+5 秒送出；唯讀後查小華同步快照。
- **觀測通道**：HTTP 回應，隨即用獨立連線讀 savedGame、moves、members；期間沒有其他同步。 再讀小華同步。
- **預期輸出**：409，GAME_PAUSED；小華同步得到 paused。
- **必須不變**：唯讀讀回的棋局識別、棋步、結果及勝方不變。 首讀兩席在線時間仍 T0、T0+4 秒。
- **預期 Red**：落子成功或改寫小華最後在線。
- **需求依據**：FR-009、FR-010、US2-2

#### BE-27 原席重啟恢復一手與當前回合

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止重啟後有效原席丟失一手棋。
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：同一資料庫於 T0+1 秒重啟 HTTP，T0+4 秒小明用舊 Bearer 向新服務同步。
- **觀測通道**：重啟前落子快照、服務重啟後同步。
- **預期輸出**：200；房碼、房和原席 ID、棋局 ID、底列第 1 欄一手、小華第 2 手、in_progress 均讀回一致。
- **必須不變**：原席勝方仍為 null。
- **預期 Red**：回傳空棋盤或原席無法恢復。
- **需求依據**：FR-011、FR-015、SC-004、US2-3

#### BE-28 房碼不能替代原席

- **類型**：TDD Slice
- **介面／seam**：B1、B3／`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止訪客利用房碼接管離線席。
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：於 T0+5 秒，小美送操作 22、原房碼及暱稱小明嘗試加入，再帶自己的 Bearer 同步。
- **觀測通道**：兩個 HTTP 回應與獨立 members。
- **預期輸出**：加入 409，ROOM_UNAVAILABLE 或 ROOM_FULL（此刻已開局且雙席仍在）；同步 403 ROOM_FORBIDDEN，兩者均不披露座位快照。
- **必須不變**：兩位原會員識別、席位及棋步不變。
- **預期 Red**：小美取得任何原席的快照或操作資格。
- **需求依據**：FR-011、FR-016、US2-3

#### BE-29 在線當前者逾時邊界不再落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止HTTP 逾時邊界公開錯誤狀態。
- **前置條件**：Fixture「HTTP 對手在線至 28 秒」
- **輸入**：T0+30 秒，小華送 `{"operationId":"20","gameId":棋局ID,"turnNumber":2,"columnNumber":1}`。
- **觀測通道**：HTTP 回應，隨即用獨立連線讀 savedGame、moves、members；期間沒有其他同步。
- **預期輸出**：409 GAME_FINISHED；唯讀 timeout、小華勝。
- **必須不變**：原棋步、棋局識別與小明最後在線時間不變。 小華在線時間也不變。
- **預期 Red**：拒絕但未保存逾時，或第 2 手被確認。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-30 已到期原當前者落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止HTTP 逾時邊界公開錯誤狀態。
- **前置條件**：Fixture「HTTP 對手在線至 28 秒」；建立 Fixture 時於 T0 追加小華第 2 手第 2 欄後再執行原定同步，故原輪小明。
- **輸入**：T0+30 秒，小明送 `{"operationId":"20","gameId":棋局ID,"turnNumber":3,"columnNumber":1}`。
- **觀測通道**：HTTP 回應，隨即用獨立連線讀 savedGame、moves、members；期間沒有其他同步。
- **預期輸出**：403 RECONNECT_EXPIRED；唯讀 timeout、小華勝。
- **必須不變**：原棋步、棋局識別與小明最後在線時間不變。 小華在線時間也不變。
- **預期 Red**：回 200 或唯讀未保存逾時。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-31 已到期席離房不被認輸覆寫

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止HTTP 逾時邊界公開錯誤狀態。
- **前置條件**：Fixture「HTTP 對手在線至 28 秒」
- **輸入**：T0+30 秒，小明送 {"operationId":"20"}。
- **觀測通道**：HTTP 回應，隨即用獨立連線讀 savedGame、moves、members；期間沒有其他同步。
- **預期輸出**：403 RECONNECT_EXPIRED；唯讀 timeout、小華勝，原小明席仍在。
- **必須不變**：原棋步、棋局識別與小明最後在線時間不變。
- **預期 Red**：錯把結果改成 resignation 或留下 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-32 仍在線對手離房保留自己的勝方

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止HTTP 逾時邊界公開錯誤狀態。
- **前置條件**：Fixture「HTTP 對手在線至 28 秒」
- **輸入**：T0+30 秒，小華送 {"operationId":"20"}。
- **觀測通道**：HTTP 回應，隨即用獨立連線讀 savedGame、moves、members；期間沒有其他同步。
- **預期輸出**：200 且唯讀 timeout、小華勝。
- **必須不變**：原棋步、棋局識別與小明最後在線時間不變。
- **預期 Red**：結果改成 resignation、小明勝。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-33 逾期席同步可讀等待且不續期

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止HTTP 逾時邊界公開錯誤狀態。
- **前置條件**：Fixture「HTTP 對手最後在線 10 秒」
- **輸入**：T0+30 秒，小明用原 Bearer 無 body 同步。
- **觀測通道**：HTTP 回應，隨即用獨立連線讀 savedGame、moves、members；期間沒有其他同步。
- **預期輸出**：200 paused、canAct=false、game.result=in_progress，唯讀兩席時間維持。
- **必須不變**：原棋步、棋局識別與小明最後在線時間不變。 小華在線時間也不變。
- **預期 Red**：小明時間更新，宣告小明可操作或給出勝方。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-34 可續局的對手同步歸來即獲勝

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止HTTP 逾時邊界公開錯誤狀態。
- **前置條件**：Fixture「HTTP 對手最後在線 10 秒」
- **輸入**：T0+30 秒，小華用原 Bearer 無 body 同步。
- **觀測通道**：HTTP 回應，隨即用獨立連線讀 savedGame、moves、members；期間沒有其他同步。
- **預期輸出**：200 finished、timeout、小華勝；唯讀保存該結果及小華最後在線 T0+30 秒。
- **必須不變**：原棋步、棋局識別與小明最後在線時間不變。
- **預期 Red**：返回仍 paused 或保存失敗。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-35 兩人同時到期同步讀作廢

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止HTTP 逾時邊界公開錯誤狀態。
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：T0+30 秒，小明用原 Bearer 無 body 同步。
- **觀測通道**：HTTP 回應，隨即用獨立連線讀 savedGame、moves、members；期間沒有其他同步。
- **預期輸出**：200 finished、void，winnerMemberId 為 null；唯讀保存作廢。
- **必須不變**：原棋步、棋局識別與小明最後在線時間不變。 小華在線時間也不變。
- **預期 Red**：回復對局或任一人獲勝。
- **需求依據**：FR-010、FR-015、US2-4

#### FE-05 斷線後在原席恢復或逾時

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／落子、等候、原頁重整
- **意圖**：防止斷線後原局無法恢復或顯示逾時結果。
- **前置條件**：Fixture「瀏覽器空局」；續局及逾時分支各建獨立房。
- **輸入**：
  1. 小明在兩個獨立房各下第 1 欄形成第一手。
  2. 隔離小明的原頁網路；小華仍同步，推進至小明最後在線起 5 秒。
  3. 續局房在小明最後在線起 29 秒接回原頁並重新整理；逾時房的小明離線至 30 秒，小華維持同步，以自己的最後在線距小明到期尚未達 5 秒為準，再查看結果。
  4. 逾時房以小明原頁接回並重新整理。
- **觀測通道**：兩分支的棋盤、提示、座位、輪次與按鈕狀態。
- **預期輸出**：
  1. 雙方看見同一底列第 1 欄、手數 1、小華行棋。
  2. 小華看到「等待重連」，盤面不變且所有棋欄暫停。
  3. 續局房回到原席、手數 1、小華可行棋；逾時房小華勝、棋欄鎖定。
  4. 逾時房仍顯示原裁定且小明無法落子。
- **必須不變**：各分支的房碼與已確認棋步一致。
- **預期 Red**：續局房重整進了新座位，或逾時後小明重整解鎖棋盤。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4

#### FE-06 認輸確認後顯示對手勝利

- **類型**：TDD Slice
- **介面／seam**：F3／離開房間
- **意圖**：防止對手離房後仍顯示可落子。
- **前置條件**：Fixture「瀏覽器空局」
- **輸入**：小明點「離開房間」，確認「離開將判為認輸」。
- **觀測通道**：小華的棋盤、提示、按鈕。
- **預期輸出**：顯示「小華獲勝。小明已認輸」，全部棋欄停用。
- **必須不變**：棋盤仍空。
- **預期 Red**：小華仍可下棋或沒有認輸結果。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

#### BE-36 成員發訊與讀取按序保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止訊息未依服務確認次序保存。
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小明送 `{"operationId":"60","messageText":"你好"}`。小華送 `{"operationId":"61","messageText":"輪到我"}`。兩位原席各 GET 訊息，首讀棋局與成員時間。
- **觀測通道**：POST 回應、兩份 GET 回應及獨立唯讀 savedGame、moves、members。
- **預期輸出**：兩次發訊 200；雙方各讀相同兩筆，依序為小明「你好」、小華「輪到我」，senderMemberId 等於各原席，sequenceNumber 為 1、2，發訊快照仍輪小華。
- **必須不變**：唯讀讀回的棋局識別、棋步、結果及勝方不變。 雙方最後在線仍 T0。
- **預期 Red**：兩位讀到不同排序，或訊息改了回合。
- **需求依據**：FR-012、FR-015、SC-005、US3-1

#### BE-37 房外不能讀既有私訊

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外訪客取得私訊。
- **前置條件**：Fixture「HTTP 有訊息」
- **輸入**：小美帶自己的 Bearer，以已知房識別 GET 訊息。
- **觀測通道**：訪客回應和小明之後的 GET。
- **預期輸出**：403 ROOM_FORBIDDEN；整份回應無既有訊息，合法小明仍讀一筆。
- **必須不變**：原訊息及送出者不變。
- **預期 Red**：回 200 或洩漏「你好」。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-38 訪客不能新增訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止被拒絕的訪客發訊仍寫入。
- **前置條件**：Fixture「HTTP 有訊息」
- **輸入**：小美送 `{"operationId":"61","messageText":"你好"}`。
- **觀測通道**：發訊回應，之後小明 GET 訊息並唯讀查棋步。
- **預期輸出**：403 ROOM_FORBIDDEN，具有可理解的繁體中文提示，GET 仍只有原訊息。
- **必須不變**：原訊息、座位與棋步不變。
- **預期 Red**：回拒絕卻讀到額外一筆雜訊。
- **需求依據**：FR-013、US3-2

#### BE-39 純空白不能新增訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止被拒絕的純空白發訊仍寫入。
- **前置條件**：Fixture「HTTP 有訊息」
- **輸入**：小華送 `{"operationId":"61","messageText":"  "}`。
- **觀測通道**：發訊回應，之後小明 GET 訊息並唯讀查棋步。
- **預期輸出**：400 MESSAGE_BLANK，具有可理解的繁體中文提示，GET 仍只有原訊息。
- **必須不變**：原訊息、座位與棋步不變。
- **預期 Red**：回拒絕卻讀到額外一筆雜訊。
- **需求依據**：FR-013、US3-2

#### BE-40 超過 100 碼位不能新增訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止被拒絕的超過 100 碼位發訊仍寫入。
- **前置條件**：Fixture「HTTP 有訊息」
- **輸入**：小華送 `{"operationId":"61","messageText":"好" 連續重複 101 次}`。
- **觀測通道**：發訊回應，之後小明 GET 訊息並唯讀查棋步。
- **預期輸出**：400 MESSAGE_TOO_LONG，具有可理解的繁體中文提示，GET 仍只有原訊息。
- **必須不變**：原訊息、座位與棋步不變。
- **預期 Red**：回拒絕卻讀到額外一筆雜訊。
- **需求依據**：FR-013、US3-2

#### BE-41 上限 100 個 Unicode 碼位可保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止以 UTF-16 單元計數使合法字串被拒絕。
- **前置條件**：Fixture「HTTP 有訊息」
- **輸入**：小華送 `{"operationId":"61","messageText":"😀" 連續重複 100 次}`。
- **觀測通道**：發訊回應、雙方 GET。
- **預期輸出**：200，新增一筆，文字等於 100 個 😀，序號 2。
- **必須不變**：第一筆仍為小明發出的「你好」。
- **預期 Red**：合法字串回 MESSAGE_TOO_LONG 或內容被截斷。
- **需求依據**：FR-012、FR-013、US3-2

#### BE-42 並送同訊息不追加第二筆

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止同操作重送消耗兩個訊息序號。
- **前置條件**：Fixture「HTTP 有訊息」
- **輸入**：同時兩次同憑證與輸入。小華送 `{"operationId":"61","messageText":"好"}`。
- **觀測通道**：兩筆 POST 及雙方 GET。
- **預期輸出**：POST 皆 200 且收據中的 message 相同，GET 恰好兩筆序號 1、2，第二筆小華「好」。
- **必須不變**：原訊息與第 1 手棋步不變。
- **預期 Red**：出現兩筆「好」或序號不同。
- **需求依據**：FR-012、FR-016、US3-1

#### BE-43 會籍保留時重啟讀回終局與原聊天室

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止重啟後終局聊天順序遺失。
- **前置條件**：Fixture「HTTP 終局」；T0 小明送操作 60「你好」，小華送 61「結束了」。
- **輸入**：同庫於 T0+1 秒重啟，兩人先用原身分 GET 訊息，再同步。
- **觀測通道**：發訊回應、重啟前後 GET、重啟後同步快照。
- **預期輸出**：等待重啟前確認兩筆；重啟後雙方讀到相同序號、原發訊者、原文字，均讀回七手、小明勝、房與原席識別。
- **必須不變**：棋步、終局及原訊息順序不變。
- **預期 Red**：重啟後第一個 GET 缺訊息，或出現其他順序及勝方。
- **需求依據**：FR-011、FR-012、FR-015、SC-004、US3-1

#### BE-44 聊天在暫離期間成功但不確認在線

- **類型**：TDD Slice
- **介面／seam**：B4、D3／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止合法發訊讓暫離玩家被當成報到。
- **前置條件**：Fixture「HTTP 對手最後在線 10 秒」
- **輸入**：於 T0+15 秒，小華送 {"operationId":"61","messageText":"等你"}。
- **觀測通道**：HTTP 回應，隨即用獨立連線讀 savedGame、moves、members；期間沒有其他同步。 首讀後以原席 GET 聊天。
- **預期輸出**：200，GET 一則「等你」，原對局仍暫停，唯讀小明最後在線 T0、小華 T0+10 秒。
- **必須不變**：唯讀讀回的棋局識別、棋步、結果及勝方不變。
- **預期 Red**：訊息成功但小華最後在線變成 T0+15 秒，或使已暫停局恢復。
- **需求依據**：FR-009、FR-010、FR-012

#### BE-45 到期原席發訊拒絕且逾時保存

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期時發訊路徑把聊天與裁定混為同一變更。
- **前置條件**：Fixture「HTTP 對手在線至 28 秒」
- **輸入**：T0+30 秒，小明送 `{"operationId":"61","messageText":"等你"}`。
- **觀測通道**：HTTP 回應，隨即用獨立連線讀 savedGame、moves、members；期間沒有其他同步。 再用未主動離房的原小華身分 GET 訊息，依原會籍唯讀公開合約核對訊息清單。
- **預期輸出**：403 RECONNECT_EXPIRED，GET 零則；首讀 timeout、小華勝。
- **必須不變**：原棋局識別、先手、棋步及兩席的最後在線時間不變。
- **預期 Red**：發訊被拒但首讀仍 in_progress，或多一則訊息。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-46 仍在線對手發訊遇逾期先保存裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期時發訊路徑把聊天與裁定混為同一變更。
- **前置條件**：Fixture「HTTP 對手在線至 28 秒」
- **輸入**：T0+30 秒，小華送 `{"operationId":"61","messageText":"等你"}`。
- **觀測通道**：HTTP 回應，隨即用獨立連線讀 savedGame、moves、members；期間沒有其他同步。 再用未主動離房的原小華身分 GET 訊息，依原會籍唯讀公開合約核對訊息清單。
- **預期輸出**：200，GET 恰一則；快照與首讀 timeout、小華勝。
- **必須不變**：原棋局識別、先手、棋步及兩席的最後在線時間不變。
- **預期 Red**：有效聊天回 200 但畫面或保存未裁定。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-47 已到期發訊不能把等候改成勝負

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期時發訊路徑把聊天與裁定混為同一變更。
- **前置條件**：Fixture「HTTP 對手最後在線 10 秒」
- **輸入**：T0+30 秒，小明送 `{"operationId":"61","messageText":"等你"}`。
- **觀測通道**：HTTP 回應，隨即用獨立連線讀 savedGame、moves、members；期間沒有其他同步。 再用未主動離房的原小華身分 GET 訊息，依原會籍唯讀公開合約核對訊息清單。
- **預期輸出**：403 RECONNECT_EXPIRED，GET 零則；首讀 in_progress，勝方為空。
- **必須不變**：原棋局識別、先手、棋步及兩席的最後在線時間不變。
- **預期 Red**：回應拒絕卻續期、加訊息或改判結果。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-48 尚可返回的離線對手發訊不算返回

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期時發訊路徑把聊天與裁定混為同一變更。
- **前置條件**：Fixture「HTTP 對手最後在線 10 秒」
- **輸入**：T0+30 秒，小華送 `{"operationId":"61","messageText":"等你"}`。
- **觀測通道**：HTTP 回應，隨即用獨立連線讀 savedGame、moves、members；期間沒有其他同步。 再用未主動離房的原小華身分 GET 訊息，依原會籍唯讀公開合約核對訊息清單。
- **預期輸出**：200，GET 恰一則；快照 paused、首讀 in_progress，勝方為空。
- **必須不變**：原棋局識別、先手、棋步及兩席的最後在線時間不變。
- **預期 Red**：發訊當成報到而判小華勝，或刷新最後在線。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-49 兩席到期發訊遭拒仍保存作廢

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期時發訊路徑把聊天與裁定混為同一變更。
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：T0+30 秒，小明送 `{"operationId":"61","messageText":"等你"}`。
- **觀測通道**：HTTP 回應，隨即用獨立連線讀 savedGame、moves、members；期間沒有其他同步。 再用未主動離房的原小華身分 GET 訊息，依原會籍唯讀公開合約核對訊息清單。
- **預期輸出**：403 RECONNECT_EXPIRED，GET 零則；首讀 void，勝方為空。
- **必須不變**：原棋局識別、先手、棋步及兩席的最後在線時間不變。
- **預期 Red**：沒寫作廢或新增訊息。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### FE-07 雙頁訊息原樣及原順序恢復

- **類型**：Acceptance Journey
- **介面／seam**：F3、F4／聊天、原頁重整
- **意圖**：防止原頁重整後改變同房訊息或遊戲。
- **前置條件**：Fixture「瀏覽器空局」；小美另一獨立情境，小明先下第 1 欄。
- **輸入**：
  1. 小明在聊天輸入 <b>將軍</b> 後送出。
  2. 小華看見第一則後，輸入「收到」並送出。
  3. 小華重新整理原分頁，小明保持在線。
  4. 小美用自己的分頁身分，對已知房識別 GET 房內訊息。
- **觀測通道**：兩個原房頁面的聊天清單、姓名、文字節點、棋盤及小美的 GET 回應。
- **預期輸出**：
  1. 雙方見小明和原字串 <b>將軍</b>，以文字節點呈現。
  2. 雙方清單依序為小明 <b>將軍</b>、小華「收到」。
  3. 原頁重整後回到小華原席，兩則訊息原排序、原發訊者及字串不變。
  4. 小美讀到 403 ROOM_FORBIDDEN，訊息數為零。
- **必須不變**：底列第 1 欄保留小明棋、手數 1 且輪小華。
- **預期 Red**：重整後排序顛倒、標記被解析，或訪客讀到任一則。
- **需求依據**：FR-011、FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-2、US3-3

#### FE-08 純空白提示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入區
- **意圖**：防止不合法輸入沒有顯示可理解原因。
- **前置條件**：Fixture「瀏覽器空局」；小明先在聊天輸入並送出「你好」。
- **輸入**：小華輸入兩個半形空格並嘗試送出。
- **觀測通道**：小華輸入區的提示、草稿與聊天清單。
- **預期輸出**：顯示「請輸入訊息」，原草稿保留；清單仍只有原「你好」。
- **必須不變**：小明「你好」不變。
- **預期 Red**：草稿清空、無提示或新增一則。
- **需求依據**：FR-013、US3-2

#### FE-09 超長提示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入區
- **意圖**：防止不合法輸入沒有顯示可理解原因。
- **前置條件**：Fixture「瀏覽器空局」；小明先在聊天輸入並送出「你好」。
- **輸入**：小華輸入101 個「好」並嘗試送出。
- **觀測通道**：小華輸入區的提示、草稿與聊天清單。
- **預期輸出**：顯示「訊息最多 100 字」，原草稿保留；清單仍只有原「你好」。
- **必須不變**：小明「你好」不變。
- **預期 Red**：草稿清空、無提示或新增一則。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機兩前景頁對手在 2 秒內看到已確認的棋與回合 | Acceptance Journey 逐手期限斷言 | FE-01 | 門檻適用每一手，規格沒有比例指標；FE-01 的前六手有新回合可量測。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、BE-05、FE-01 |
| FR-002 | US1 | DB-02、BE-02、BE-03、BE-04、BE-08 |
| FR-003 | US1 | DB-03、BE-06、FE-01 |
| FR-004 | US1 | BE-09、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-04、BE-09、BE-11、BE-12、BE-13、BE-14、BE-15、BE-24、FE-01、DB-06、DB-07 |
| FR-006 | US1 | BE-18、BE-19、BE-20、BE-21、BE-22、BE-23、FE-01 |
| FR-007 | US1 | BE-07、BE-08 |
| FR-008 | US2 | DB-14、DB-16、BE-25、FE-06 |
| FR-009 | US2、US3 | DB-05、DB-06、DB-07、DB-12、BE-26、FE-05、BE-44 |
| FR-010 | US2、US3 | DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、DB-21、DB-22、BE-25、BE-26、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、FE-05、BE-44、BE-45、BE-46、BE-47、BE-48、BE-49 |
| FR-011 | US2、US3 | DB-08、BE-27、BE-28、FE-05、BE-43、FE-07 |
| FR-012 | US3 | BE-36、BE-41、BE-42、BE-43、BE-44、BE-45、BE-46、BE-47、BE-48、BE-49、FE-07 |
| FR-013 | US3 | BE-37、BE-38、BE-39、BE-40、BE-41、FE-07、FE-08、FE-09 |
| FR-014 | US3 | FE-07 |
| FR-015 | US1、US2、US3 | DB-01、DB-03、DB-04、BE-05、BE-09、BE-18、BE-19、BE-20、BE-21、BE-22、BE-23、DB-05、DB-09、DB-10、DB-11、DB-13、DB-15、DB-17、DB-18、DB-19、DB-20、DB-21、DB-22、BE-27、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、FE-05、BE-36、BE-43、BE-45、BE-46、BE-47、BE-48、BE-49、FE-07 |
| FR-016 | US1、US2、US3 | DB-02、DB-03、DB-04、BE-01、BE-02、BE-06、BE-07、BE-10、BE-16、BE-17、BE-24、DB-09、DB-10、DB-11、DB-13、DB-14、DB-15、DB-17、DB-18、DB-19、DB-20、DB-21、DB-22、BE-25、BE-28、BE-42、BE-45、BE-46、BE-47、BE-48、BE-49 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | DB-04、BE-10 |
| SC-004 | US2、US3 | BE-27、FE-05、BE-43、FE-07 |
| SC-005 | US3 | BE-36、BE-37、FE-07 |

- SC-003 只在後端驗證同一請求真並送及一次提交，瀏覽器正常按鈕會在確認期間停用。NFR-001、SC-002、FR-017、FR-018 只在瀏覽器驗證，因為其輸出是可見時間、模式操作及樣式。FR-014 由畫面使用文字節點斷言，後端只保護原始字串。

## 風險與未涵蓋

- **裁定歸因**：後端 HTTP 的同步、離房、落子、發訊息及 online 排程可評估同一房。單有拒絕和稍後快照不能證明何者保存裁定。直接 Store 測試不啟動排程，先呼叫一個目標寫入，再新連線唯讀。假如該寫入漏做，讀到 in_progress 的 Red 會保留；沒有另一項作業可補寫。HTTP 案仍保留 Bearer、路由、錯誤對映及已保存結果，與 Store 對應為 DB-09／BE-29、DB-10／BE-30、DB-13／BE-31、DB-14／BE-32、DB-17／BE-33、DB-19／BE-34、DB-21／BE-35。所有有競爭的 HTTP 案都不能據此證明該 HTTP 請求是唯一寫入者。
- **候選與限制**：對逾期者及仍合資格對手的 play/leave/sync，對照各操作、原憑證、門檻與狀態。OnlineRoom.evaluate/checkIn 可檢查純規則，OnlineRoom.play/resign/finish 可改記憶體結果，均不能證明交易提交或原身分核對。OnlineRoomService.play/leave/sync 保留原 Bearer，但現有宣告沒有獨立且排除 online 排程的裝配證據。直接 Store 的 play/leave/sync 以等價 tokenHash 命令保留資格與交易，排除其他寫入者。Store assessRooms 是定時操作的目標入口，對其餘情境是可能先寫入的競爭者。create/join/ready 在已開局期限情境無同等業務效果；savedGame/moves/members 只取證。
- **發訊息期限**：B4 各角色及各期限分支保留 HTTP、只讀保存棋局和成員時間、讀取訊息確認是否追加。研究與參考沒有可確認的公開聊天 Service/Store 寫入、排程隔離或寫入順序證據。若漏做裁定而排程先提交，HTTP 案可能通過。Store 的 play/leave/sync 即使得出同一勝方，也無法承接發訊請求本身的責任；目前只能驗證 HTTP 回應、訊息效果及最終保存值。
- **時間與保存**：合約以門檻生效，按 FR-010 在到期時判定對手在線資格。研究未證實正式服務排程啟用狀態、跨所有元件的注入 Clock 或可控的資料存取故障點。暫停是否由特定命令在回應前保存，以及 SQL 部分失敗與回滾後定時重試，欠缺對應只讀狀態或故障注入證據；保存棋步、裁定與時間由已列的公開入口覆蓋。
- **既有模式與量測**：研究確認可用的資料是參考宣告；人機策略及原模式完整規則待原應用基線。雙頁時間只涵蓋規格所訂的本機前景環境。不自訂未規定的錯誤文案、逾時之外的真人網路延遲門檻或抽籤機率分布。
