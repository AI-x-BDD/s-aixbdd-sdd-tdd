# 收斂評估：四子棋線上雙人對戰

> 歷史紀錄。以下任務號與行號對應[原始任務](tasks-original.md)和[舊計畫](../../docs/挑戰4/第三題-計畫對照/舊計畫-HEAD.md)。現行版本請看[正式任務對照](../../docs/挑戰4/第三題-計畫對照/正式任務對照.md)。

- **spec 目錄**：`specs/006-connect-four-online-pvp/`
- **程式目錄**：`connect-four/`
- **輪次**：7

## 第 1 輪

- **日期**：2026-12-13
- **評估狀態**：HEAD `a8e4cc9`，檢查開始時工作目錄乾淨。review_base `03a197cfb31cfa2e6b1a39627505fadba8912cde` 是 HEAD 的祖先。依 converge 進行靜態檢查，未啟動服務、執行測試或重測延遲。
- **結果**：有缺口（附加任務 10、上游缺口 3、不處理 0）

### 檢查範圍

| 項目 | 數量 | 說明 |
|---|---|---|
| 功能需求 | 16 | FR-001～016，含 Step 7 更新及 Step 8 D 類移交 |
| 非功能需求 | 1 | NFR-001，NF-01 有 10 手雙頁量測與 2 秒判定 |
| 成功標準 | 5 | SC-001～005，無排除。對照 FE-01、NF-01、BE-12、DB-03、BE-23、FE-03、BE-30、FE-04 |
| User Story 情境 | 15 | US1 6、US2 6、US3 3 |
| Edge Case | 5 | 搶席或同手、舊快照、末格連四、30 秒邊界、回應遺失重送 |
| 系統介面 | 16 | D1～D4、B1～B7、F1～F5。七個線上 POST 與七張資料表均可對應，原模式與健康探針沿用既有入口 |
| 技術決定 | 5 | research.md §1～5 及 techstack.md。比對部署、身分與同步、交易、時鐘與排程、測試隔離 |
| 憲法規則 | 5 | .agents/constitution/shared.md Rule 1、skills/implement/code.md Rule 1～4，兩檔皆已讀。Java 分層及 Vue script setup 符合。缺 notification/，本輪無通知介面 |
| 任務 | 131 | T001～131 逐項追查程式、測試及設定。按最終行為檢查，例如 T073 取代 T070 的暫時同步限制。靜態證據可定位測試及斷言，無法證明各次歷史紅燈與綠燈 |
| 待確認 | 1 | tasks.md:915 待確認 1，見 G7、G8 |

程式範圍（以 `connect-four/` 為根目錄，所列路徑均存在）：

- 前端：`frontend/index.html`、`frontend/src/` 下的 main.js、App.vue、gameApi.js、onlineGameApi.js、onlineRoomSnapshot.js、components/{GameBoard,OnlineRoom,OnlineChat}.vue。
- 後端：`backend/src/main/java/tw/connectfour/` 下的 ConnectFourApplication、controller/{GameController,HealthController,OnlineRoomController,OnlineRoomErrorHandler}、service/{GameService,OnlineRoomService,OnlinePresenceScheduler}、domain/{Board,Game,Participant,RobotStrategy,OnlineRoom}、persistence/OnlineRoomStore 各 Java 檔。
- 資料與設定：`backend/src/main/resources/` 下兩份 application 設定及 db/migration/V1～V3，backend/pom.xml、compose.online.yml、.gitignore、README.md、frontend/package.json、vite.config.js 與兩份 Playwright 設定。
- 測試：`backend/src/test/java/tw/connectfour/` 下 ApplicationSmokeTest、BoardTest、GameHttpTest、GameTest、RobotStrategyTest 及 online/{OnlineRoomHttpIT,OnlineRoomStoreIT,OnlineRoomTest,OnlineTestEnvironment}。前端為 `frontend/test/onlineRoomSnapshot.test.js` 及 `frontend/e2e/` 下 game.spec.js、smoke.spec.js、online/online-game.spec.js。
- 搜尋關鍵字：B1 `createOnlineRoom`、B2 `joinOnlineRoom`、B3 `syncOnlineRoom`、B4 `readyOnlineRoom`、B5 `playOnlineMove`、B6 `leaveOnlineRoom`、B7 `sendOnlineMessage`。D1 `online_rooms`、`online_room_members`、`online_operation_receipts`，D2 `online_games`、`online_moves`，D3 `online_room_presence`，D4 `online_messages`。git grep 命中控制器、儲存層及三份遷移，共 5 檔，新增 0 檔。

任務對照索引（行號對應本輪 HEAD，測試與實作按相同案例編號核對）：

- T001～005：pom.xml、Compose、Vite、Playwright、OnlineTestEnvironment.java:21-60 及 README.md:41-76、123-137。歷史煙霧紀錄不等同本輪實測。
- T006～011、T076～078、T118～120：DB-01～04 對應 OnlineRoomStoreIT.java:54、97、135、178，核對 V1～V3、寫入、還原與訊息。
- T012～068：BE-01～19 對應 OnlineRoomHttpIT.java:51-550，核對建房、入座、準備、授權、下棋、重送與結算。T069～075 對照 online-game.spec.js:63-169、onlineRoomSnapshot.test.js:5-32 與前端同步。
- T079～084、T091～114：BE-20～29 對照 OnlineRoomHttpIT.java:670-976、OnlineRoomStore.java:726-865。T085～090 對照 OnlineRoomTest.java:23-55 及 OnlineRoom.java:100-126。T115～117 對照 online-game.spec.js:172-249、OnlineRoom.vue 的離線、離開與終局畫面。
- T121～129：BE-30、31 及 FE-04 對應 OnlineRoomHttpIT.java:977-1029、online-game.spec.js:250 起及 OnlineChat.vue、OnlineRoom.vue。T130～131 對照原模式測試及 README.md:86-137。Step 8 的覆蓋率待決清單不直接計為缺失功能。

### 缺口

| ID | 缺口類型 | 嚴重度 | 來源 | 證據 | 剩餘工作 | 處理 |
|---|---|---|---|---|---|---|
| G1 | 部分 | CRITICAL | 程式憲法 Rule 3、T130 | [connect-four/frontend/e2e/game.spec.js:22-24](../../connect-four/frontend/e2e/game.spec.js#L22)。兩個版面測試的名稱以 QA-03 開頭。005 testplan.md:325 將這些檢查列在 FE-01、FE-06，QA-03 是驗收單編號。 | 同機、人機分別以 FE-01、FE-06 開頭，保留 QA-03 作為補充描述。 | 附加任務 |
| G2 | 部分 | CRITICAL | 程式憲法 Rule 4、tasks.md:9 | [connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java:672-679](../../connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java#L672)、[connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomStoreIT.java:137-157](../../connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomStoreIT.java#L137)、[connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomTest.java:25-33](../../connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomTest.java#L25)、[connect-four/frontend/e2e/online/online-game.spec.js:174-187](../../connect-four/frontend/e2e/online/online-game.spec.js#L174)。四個測試檔有整行僅寫 Arrange、Act、Assert 的註解。按 Rule 4 的繁中要求檢查，這些段落缺繁中說明。 | 保留技術名稱，補上繁中情境、動作與斷言說明，涵蓋相同寫法。 | 附加任務 |
| G3 | 部分 | CRITICAL | shared.md Rule 1 | [specs/006-connect-four-online-pvp/tasks.md:896-899](tasks-original.md#L896)、[specs/006-connect-four-online-pvp/tasks.md:906-910](tasks-original.md#L906)。執行順序及 Notes 含整句英文說明，例如 Each story should be independently completable and testable。 | 由 tasks 整理既有模板說明為臺灣繁體中文，保留指令、識別字與技術術語。 | 上游缺口：`tasks` |
| G4 | 部分 | HIGH | Step 8 D、FR-007、FR-016、B4 | [connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java:760-768](../../connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java#L760)、[connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java:645-654](../../connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java#L645)、[connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java:401-411](../../connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java#L401)、[connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java:142-147](../../connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java#L142)、[connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java:269-270](../../connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java#L269)。開局前離房清空 active_seat。ready 查不到現役席位即返回空值，早於第 407 行讀取回執。推得 404 ROOM_NOT_FOUND，違反 contracts/openapi.yaml:7、346 的失席重送規則。 | 原身分重送已成功準備時，核對操作種類、目標與輸入，回 200、原 receipt 和 room: null。另測新操作 404、同鍵異操作 409、準備狀態不復原。 | 附加任務 |
| G5 | 部分 | HIGH | Step 8 D、FR-012、013、015、016、B7 | [connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java:95-112](../../connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java#L95)、[connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java:212-220](../../connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java#L212)、[connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java:269-270](../../connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java#L269)、[connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomErrorHandler.java:22-25](../../connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomErrorHandler.java#L22)。已成功發訊後於開局前離房，身分檢查早於第 103 行讀回執，推得 404。contracts/openapi.yaml:7、198、346、384 允許重取原訊息編號，房外新操作仍受限。 | 只對原憑證與相同有效請求回 200、原 messageNumber 和 room: null。驗證無第二筆訊息、無內容或快照外洩。新操作拒絕，原識別值改內容回 409。 | 附加任務 |
| G6 | 部分 | HIGH | FR-002、016、B2、US1 情境 2 | [connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java:359-379](../../connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java#L359)、[connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java:281-295](../../connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java#L281)、[connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java:121-127](../../connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java#L121)。房滿時拋出 SeatUnavailable 並回滾，只有成功入座才存回執。若另一人離房後再送同一個曾遭拒的加入請求，重讀查無結果，可能從 409 變成 200 並入座。與 contracts/openapi.yaml:7、58 的原結果重送要求有落差。 | 以有效房碼重現滿房拒絕、釋位、原操作重送、另開新操作四步。保留已確定的原拒絕結果，只有新操作能取得空位。 | 附加任務 |
| G7 | 部分 | HIGH | FR-001、016、research.md:20-23、tasks.md:915 | [connect-four/frontend/src/components/OnlineRoom.vue:85-105](../../connect-four/frontend/src/components/OnlineRoom.vue#L85)、[connect-four/frontend/src/components/OnlineRoom.vue:130-136](../../connect-four/frontend/src/components/OnlineRoom.vue#L130)、[connect-four/frontend/src/onlineGameApi.js:22-37](../../connect-four/frontend/src/onlineGameApi.js#L22)。建房或加入已提交但回應遺失時，尚未記住房間。再次提交會取得新 operationId，重整還會重建憑證，無法回放原入座結果。伺服器可能已為該人保留席位。 | 由 ui-plan 決定結果未明時的原操作重試入口、修改輸入與放棄的界線。重試沿用原身分、輸入與操作碼。驗證不多建房、不占第二席。 | 上游缺口：`ui-plan` |
| G8 | 部分 | MEDIUM | Notes 待確認 1、T070、T116、T128 | [specs/006-connect-four-online-pvp/tasks.md:915](tasks-original.md#L915)、[connect-four/frontend/src/onlineGameApi.js:15-18](../../connect-four/frontend/src/onlineGameApi.js#L15)、[connect-four/frontend/src/components/OnlineRoom.vue:49-51](../../connect-four/frontend/src/components/OnlineRoom.vue#L49)、[connect-four/frontend/src/components/OnlineRoom.vue:117-126](../../connect-four/frontend/src/components/OnlineRoom.vue#L117)。contracts/openapi.yaml:251-264 定義 MISSING_CREDENTIAL、OPERATION_MISMATCH、SEAT_ALREADY_BOUND 等。ui/plan.md §5 缺各自恢復方式，前端僅傳遞訊息，無錯誤碼可供分流。 | 由 ui-plan 定義三種拒絕的提示、保留資料、返回及可重試條件。區分已知拒絕與 G7 回應遺失。 | 上游缺口：`ui-plan` |
| G9 | 部分 | MEDIUM | F2、F3、FR-003、004、ui/plan.md:39、93-95 | [connect-four/frontend/src/components/OnlineRoom.vue:188-198](../../connect-four/frontend/src/components/OnlineRoom.vue#L188)、[connect-four/frontend/src/components/OnlineRoom.vue:232-242](../../connect-four/frontend/src/components/OnlineRoom.vue#L232)。列表只列暱稱及本人的等待提示。缺少本人席位、空席、兩席各自準備狀態與玩家卡識別。相同暱稱時難辨自己與先後手。 | 依 assignedSeat、youMemberId、ready、firstMemberId 標示空席、自己及雙方狀態。驗證同名、補位、單人已準備及兩種先手。 | 附加任務 |
| G10 | 部分 | MEDIUM | F1、ui/plan.md:107、117 | [connect-four/frontend/src/components/OnlineRoom.vue:171-185](../../connect-four/frontend/src/components/OnlineRoom.vue#L171)、[connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java:113-116](../../connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java#L113)。暱稱與房碼使用 required 和 maxlength，錯誤統一顯示在表單上方。空白及超限時缺少規定的欄下個別原因。 | 依 UI 規劃顯示各欄繁中提示，保留輸入，驗證空白、255／256、16／17 邊界。 | 附加任務 |
| G11 | 部分 | MEDIUM | FR-009、010、D3、research.md:44-46 | [connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java:88-117](../../connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java#L88)、[connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java:394-435](../../connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java#L394)、[connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java:627-641](../../connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java#L627)、[connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java:795-813](../../connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java#L795)。同步在房鎖內執行 assess，但發訊及已開局後再次準備直接產出快照。若跨越 5 或 30 秒而排程尚未處理，回應可能仍是 playing。data/data-model.dbml:126 要求在鎖內依原報到時間判定。 | 對進行中與暫停中的房間統一先裁定期限再產出快照，沿用等待及聊天規則。驗證排程延遲時不延長期限、不覆寫終局。 | 附加任務 |
| G12 | 部分 | LOW | F3、ui/plan.md:109、120 | [connect-four/frontend/src/components/OnlineRoom.vue:147-151](../../connect-four/frontend/src/components/OnlineRoom.vue#L147)、[connect-four/frontend/src/components/OnlineRoom.vue:171-174](../../connect-four/frontend/src/components/OnlineRoom.vue#L171)、[connect-four/frontend/src/components/OnlineRoom.vue:232-242](../../connect-four/frontend/src/components/OnlineRoom.vue#L232)。滿欄及其他落子錯誤寫入右側房間資訊的共用提示。窄畫面時提示位於棋盤後方。 | 讓落子拒絕原因出現在棋盤上方，保留原棋盤和回合，下一次同步或操作時依狀態清除。 | 附加任務 |
| G13 | 部分 | LOW | T004、T018、BE-03、testplan.md:203-214 | [connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java:24-42](../../connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java#L24)、[connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java:37-48](../../connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java#L37)、[connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java:165-180](../../connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java#L165)。測試共用類別層級資料庫。BE-03 只以固定不存在的房碼斷言 404，缺少空資料起點與查無新增房間的直接證據。 | 隔離此案例的資料，核對操作前後房間數及席位不變。保留原有 404 與文字斷言。 | 附加任務 |

**Step 8 D 類判定**：G4、G5 依 [API 合約總則](contracts/openapi.yaml#L7)及[失席回應定義](contracts/openapi.yaml#L346)判定不符。這裡的離房指開局前釋位。既有回執只可由原憑證以相同操作識別值及相同有效輸入取回。房外新操作仍拒絕，不能讀取訊息或最新房況。可參考 [入座回放](../../connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java#L253) 與 [回執比對](../../connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java#L447)。狀態碼由控制流程推得，尚未送出 HTTP 請求。

### 下一步

1. 等使用者確認。建議先由 `tasks` 整理 G3 既有文字，由 `ui-plan` 補齊 G7、G8 的重試與錯誤回饋設計。
2. 上游文件更新後重跑 `converge`，用新一輪編號追蹤未解缺口。
3. 依最新結果執行 `tasks` 附加模式，將仍需處理的附加任務排入新的 Convergence Phase。本輪對應 G1、G2、G4～G6、G9～G13。優先補 G4～G6 的原操作重送與新操作對照測試。
4. `implement` 只執行新增 Phase，完成後再執行 `converge`。

## 第 2 輪

- **日期**：2026-12-13
- **評估狀態**：HEAD `e69ab38`，工作目錄乾淨。沿用首輪 review_base。靜態對照，未執行測試。
- **結果**：有缺口（附加任務 12、上游缺口 0、不處理 0）

### 檢查範圍

| 項目 | 數量 | 說明 |
|---|---|---|
| 功能需求 | 16 | FR-001～016，含 Step 7 更新及 Step 8 D 類移交 |
| 非功能需求 | 1 | NFR-001，NF-01 有 10 手雙頁量測與 2 秒判定 |
| 成功標準 | 5 | SC-001～005，無排除。對照 FE-01、NF-01、BE-12、DB-03、BE-23、FE-03、BE-30、FE-04 |
| User Story 情境 | 15 | US1 6、US2 6、US3 3 |
| Edge Case | 5 | 搶席或同手、舊快照、末格連四、30 秒邊界、回應遺失重送 |
| 系統介面 | 16 | D1～D4、B1～B7、F1～F5。七個線上 POST 與七張資料表均可對應，原模式與健康探針沿用既有入口 |
| 技術決定 | 5 | research.md §1～5 及 techstack.md。比對部署、身分與同步、交易、時鐘與排程、測試隔離 |
| 憲法規則 | 5 | .agents/constitution/shared.md Rule 1、skills/implement/code.md Rule 1～4，兩檔皆已讀。Java 分層及 Vue script setup 符合。缺 notification/，本輪無通知介面 |
| 任務 | 131 | T001～T131 依來源與實作逐項比對，沿用第一輪對照索引。 |
| 待確認 | 1 | Notes 待確認 1 已由 ui/plan.md §4、§5 與使用者核准決定補齊 |
| 前一輪缺口 | 13 | 見下列重新確認及本輪缺口表 |

程式範圍：和第 1 輪相同。搜尋關鍵字與歸屬同第一輪，新增 0 檔。

前一輪缺口的重新確認：

- G3 已解決。`tasks.md:896-910` 已改用繁中說明，保留解析標記。
- G7、G8 上游決定已補入 `ui/plan.md:88-90`、`ui/plan.md:121-126` 及 `ui/plan.md:144-149`，實作仍缺，轉 G19、G20。

### 缺口

| ID | 缺口類型 | 嚴重度 | 來源 | 證據 | 剩餘工作 | 處理 |
|---|---|---|---|---|---|---|
| G14 | 部分 | CRITICAL | 第 1 輪 G1、程式憲法 Rule 3、T130 | [connect-four/frontend/e2e/game.spec.js:22-24](../../connect-four/frontend/e2e/game.spec.js#L22)。兩個版面測試的名稱以 QA-03 開頭。005 testplan.md:325 將這些檢查列在 FE-01、FE-06，QA-03 是驗收單編號。 | 同機、人機分別以 FE-01、FE-06 開頭，保留 QA-03 作為補充描述。 | 附加任務 |
| G15 | 部分 | CRITICAL | 第 1 輪 G2、程式憲法 Rule 4、tasks.md:9 | [connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java:672-679](../../connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java#L672)、[connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomStoreIT.java:137-157](../../connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomStoreIT.java#L137)、[connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomTest.java:25-33](../../connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomTest.java#L25)、[connect-four/frontend/e2e/online/online-game.spec.js:174-187](../../connect-four/frontend/e2e/online/online-game.spec.js#L174)。四個測試檔有整行僅寫 Arrange、Act、Assert 的註解。按 Rule 4 的繁中要求檢查，這些段落缺繁中說明。 | 保留技術名稱，補上繁中情境、動作與斷言說明，涵蓋相同寫法。 | 附加任務 |
| G16 | 部分 | HIGH | 第 1 輪 G4、Step 8 D、FR-007、FR-016、B4 | [connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java:760-768](../../connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java#L760)、[connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java:645-654](../../connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java#L645)、[connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java:401-411](../../connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java#L401)、[connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java:142-147](../../connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java#L142)、[connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java:269-270](../../connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java#L269)。開局前離房清空 active_seat。ready 查不到現役席位即返回空值，早於第 407 行讀取回執。推得 404 ROOM_NOT_FOUND，違反 contracts/openapi.yaml:7、346 的失席重送規則。 | 原身分重送已成功準備時，核對操作種類、目標與輸入，回 200、原 receipt 和 room: null。另測新操作 404、同鍵異操作 409、準備狀態不復原。 | 附加任務 |
| G17 | 部分 | HIGH | 第 1 輪 G5、Step 8 D、FR-012、013、015、016、B7 | [connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java:95-112](../../connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java#L95)、[connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java:212-220](../../connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java#L212)、[connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java:269-270](../../connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java#L269)、[connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomErrorHandler.java:22-25](../../connect-four/backend/src/main/java/tw/connectfour/controller/OnlineRoomErrorHandler.java#L22)。已成功發訊後於開局前離房，身分檢查早於第 103 行讀回執，推得 404。contracts/openapi.yaml:7、198、346、384 允許重取原訊息編號，房外新操作仍受限。 | 只對原憑證與相同有效請求回 200、原 messageNumber 和 room: null。驗證無第二筆訊息、無內容或快照外洩。新操作拒絕，原識別值改內容回 409。 | 附加任務 |
| G18 | 部分 | HIGH | 第 1 輪 G6、FR-002、016、B2、US1 情境 2 | [connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java:359-379](../../connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java#L359)、[connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java:281-295](../../connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java#L281)、[connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java:121-127](../../connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java#L121)。房滿時拋出 SeatUnavailable 並回滾，只有成功入座才存回執。若另一人離房後再送同一個曾遭拒的加入請求，重讀查無結果，可能從 409 變成 200 並入座。與 contracts/openapi.yaml:7、58 的原結果重送要求有落差。 | 以有效房碼重現滿房拒絕、釋位、原操作重送、另開新操作四步。保留已確定的原拒絕結果，只有新操作能取得空位。 | 附加任務 |
| G19 | 部分 | HIGH | 第 1 輪 G7、FR-001、016、research.md:20-23、tasks.md:915 | [connect-four/frontend/src/components/OnlineRoom.vue:85-105](../../connect-four/frontend/src/components/OnlineRoom.vue#L85)、[connect-four/frontend/src/components/OnlineRoom.vue:130-136](../../connect-four/frontend/src/components/OnlineRoom.vue#L130)、[connect-four/frontend/src/onlineGameApi.js:22-37](../../connect-four/frontend/src/onlineGameApi.js#L22)。建房或加入已提交但回應遺失時，尚未記住房間。再次提交會取得新 operationId，重整還會重建憑證，無法回放原入座結果。伺服器可能已為該人保留席位。 | 依 ui/plan.md:88、121-122、144、149 實作原操作重試與稍後處理。重試沿用原身分、輸入與操作碼。驗證不多建房、不占第二席。 | 附加任務 |
| G20 | 部分 | MEDIUM | 第 1 輪 G8、Notes 待確認 1、T070、T116、T128 | [specs/006-connect-four-online-pvp/tasks.md:915](tasks-original.md#L915)、[connect-four/frontend/src/onlineGameApi.js:15-18](../../connect-four/frontend/src/onlineGameApi.js#L15)、[connect-four/frontend/src/components/OnlineRoom.vue:49-51](../../connect-four/frontend/src/components/OnlineRoom.vue#L49)、[connect-four/frontend/src/components/OnlineRoom.vue:117-126](../../connect-four/frontend/src/components/OnlineRoom.vue#L117)。contracts/openapi.yaml:251-264 定義 MISSING_CREDENTIAL、OPERATION_MISMATCH、SEAT_ALREADY_BOUND 等。ui/plan.md:123-126、145-149 已定義恢復方式，前端僅傳遞訊息，無錯誤碼可供分流。 | 依 UI 規劃實作三種拒絕的提示、保留資料、返回及可重試條件。區分已知拒絕與 G7 回應遺失。 | 附加任務 |
| G21 | 部分 | MEDIUM | 第 1 輪 G9、F2、F3、FR-003、004、ui/plan.md:39、104-106 | [connect-four/frontend/src/components/OnlineRoom.vue:188-198](../../connect-four/frontend/src/components/OnlineRoom.vue#L188)、[connect-four/frontend/src/components/OnlineRoom.vue:232-242](../../connect-four/frontend/src/components/OnlineRoom.vue#L232)。列表只列暱稱及本人的等待提示。缺少本人席位、空席、兩席各自準備狀態與玩家卡識別。相同暱稱時難辨自己與先後手。 | 依 assignedSeat、youMemberId、ready、firstMemberId 標示空席、自己及雙方狀態。驗證同名、補位、單人已準備及兩種先手。 | 附加任務 |
| G22 | 部分 | MEDIUM | 第 1 輪 G10、F1、ui/plan.md:118、134 | [connect-four/frontend/src/components/OnlineRoom.vue:171-185](../../connect-four/frontend/src/components/OnlineRoom.vue#L171)、[connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java:113-116](../../connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java#L113)。暱稱與房碼使用 required 和 maxlength，錯誤統一顯示在表單上方。空白及超限時缺少規定的欄下個別原因。 | 依 UI 規劃顯示各欄繁中提示，保留輸入，驗證空白、255／256、16／17 邊界。 | 附加任務 |
| G23 | 部分 | MEDIUM | 第 1 輪 G11、FR-009、010、D3、research.md:44-46 | [connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java:88-117](../../connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java#L88)、[connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java:394-435](../../connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java#L394)、[connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java:627-641](../../connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java#L627)、[connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java:795-813](../../connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java#L795)。同步在房鎖內執行 assess，但發訊及已開局後再次準備直接產出快照。若跨越 5 或 30 秒而排程尚未處理，回應可能仍是 playing。data/data-model.dbml:126 要求在鎖內依原報到時間判定。 | 對進行中與暫停中的房間統一先裁定期限再產出快照，沿用等待及聊天規則。驗證排程延遲時不延長期限、不覆寫終局。 | 附加任務 |
| G24 | 部分 | LOW | 第 1 輪 G12、F3、ui/plan.md:120、137 | [connect-four/frontend/src/components/OnlineRoom.vue:147-151](../../connect-four/frontend/src/components/OnlineRoom.vue#L147)、[connect-four/frontend/src/components/OnlineRoom.vue:171-174](../../connect-four/frontend/src/components/OnlineRoom.vue#L171)、[connect-four/frontend/src/components/OnlineRoom.vue:232-242](../../connect-four/frontend/src/components/OnlineRoom.vue#L232)。滿欄及其他落子錯誤寫入右側房間資訊的共用提示。窄畫面時提示位於棋盤後方。 | 讓落子拒絕原因出現在棋盤上方，保留原棋盤和回合，下一次同步或操作時依狀態清除。 | 附加任務 |
| G25 | 部分 | LOW | 第 1 輪 G13、T004、T018、BE-03、testplan.md:203-214 | [connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java:24-42](../../connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java#L24)、[connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java:37-48](../../connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java#L37)、[connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java:165-180](../../connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java#L165)。測試共用類別層級資料庫。BE-03 只以固定不存在的房碼斷言 404，缺少空資料起點與查無新增房間的直接證據。 | 隔離此案例的資料，核對操作前後房間數及席位不變。保留原有 404 與文字斷言。 | 附加任務 |

### 下一步

1. 執行 `tasks` 附加模式，加入本輪缺口。
2. 以 `implement` 只執行新 Phase。
3. 完成後再執行 `converge`。

## 第 3 輪

- **日期**：2026-12-13
- **評估狀態**：HEAD `8160275`，工作目錄乾淨。沿用首輪 review_base。靜態對照，未執行測試。
- **結果**：已收斂（附加任務 0、上游缺口 0、不處理 0）

### 檢查範圍

| 項目 | 數量 | 說明 |
|---|---|---|
| 功能需求 | 16 | FR-001～016，含 Step 7 更新及 Step 8 D 類移交 |
| 非功能需求 | 1 | NFR-001，NF-01 有 10 手雙頁量測與 2 秒判定 |
| 成功標準 | 5 | SC-001～005，無排除。對照 FE-01、NF-01、BE-12、DB-03、BE-23、FE-03、BE-30、FE-04 |
| User Story 情境 | 15 | US1 6、US2 6、US3 3 |
| Edge Case | 5 | 搶席或同手、舊快照、末格連四、30 秒邊界、回應遺失重送 |
| 系統介面 | 16 | D1～D4、B1～B7、F1～F5。七個線上 POST 與七張資料表均可對應，原模式與健康探針沿用既有入口 |
| 技術決定 | 5 | research.md §1～5 及 techstack.md。比對部署、身分與同步、交易、時鐘與排程、測試隔離 |
| 憲法規則 | 5 | .agents/constitution/shared.md Rule 1、skills/implement/code.md Rule 1～4，兩檔皆已讀。Java 分層及 Vue script setup 符合。缺 notification/，本輪無通知介面 |
| 任務 | 143 | T001～T143 依來源與實作逐項比對，沿用第一輪對照索引。T132～143 依序對應 G14～25。 |
| 待確認 | 1 | Notes 待確認 1 已由 ui/plan.md §4、§5 與使用者核准決定補齊 |
| 前一輪缺口 | 12 | 見下列重新確認及本輪缺口表 |

程式範圍：和第 1 輪相同。搜尋關鍵字與歸屬同第一輪，新增 0 檔。

前一輪缺口的重新確認：

- G14、G15：`connect-four/frontend/e2e/game.spec.js:22-24` 依模式產生 FE-01、FE-06。後端 online/OnlineRoomHttpIT.java:734、OnlineRoomStoreIT.java:137、OnlineRoomTest.java:25 及 frontend/e2e/online/online-game.spec.js:174 已補繁中註解。
- G16、G17：`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java:74-76`、同檔 106-111、419-426 允許失席後只重取同一回執。OnlineRoomHttpIT.java:278、1073 驗證 200、404、409 與原資料。
- G18：OnlineRoomStore.java:369-398 將滿房拒絕入庫並回放。OnlineRoomHttpIT.java:52 驗證原操作遭拒與新操作補位。
- G19、G20：`connect-four/frontend/src/components/OnlineRoom.vue:72-128`、193-216、260-308 與 onlineGameApi.js 實作手動重試、保留身分及三類拒絕。online-game.spec.js:312-393 驗證重整與回執、草稿及確認切換。
- G21、G22：OnlineRoom.vue:50-53、294-299、314-328 顯示兩席資訊、本人標記及欄下錯誤。online-game.spec.js:394-438 涵蓋同名與長度邊界。
- G23：OnlineRoomStore.java:111、426 在交易鎖內依原報到時間評估。OnlineRoomHttpIT.java:785 檢查兩條操作的暫停及逾時。
- G24：OnlineRoom.vue:229-245、373 將落子拒絕移至盤上。online-game.spec.js:439 驗證窄畫面位置與下一手清除。
- G25：`connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java:187-217` 使用獨立 MySQL 與服務，驗證 404 前後兩表皆空。

### 缺口

| ID | 缺口類型 | 嚴重度 | 來源 | 證據 | 剩餘工作 | 處理 |
|---|---|---|---|---|---|---|

### 下一步

本輪不執行 `tasks` 附加模式，無須再次執行 `converge`。

## 第 4 輪

- **日期**：2026-12-13
- **評估狀態**：HEAD `416d14b`，工作目錄乾淨。沿用首輪 review_base。靜態對照，未執行測試。
- **結果**：已收斂（附加任務 0、上游缺口 0、不處理 0）

### 檢查範圍

| 項目 | 數量 | 說明 |
|---|---|---|
| 功能需求 | 16 | FR-001～016，含 Step 7 更新及 Step 8 D 類移交 |
| 非功能需求 | 1 | NFR-001，NF-01 有 10 手雙頁量測與 2 秒判定 |
| 成功標準 | 5 | SC-001～005，無排除。對照 FE-01、NF-01、BE-12、DB-03、BE-23、FE-03、BE-30、FE-04 |
| User Story 情境 | 15 | US1 6、US2 6、US3 3 |
| Edge Case | 5 | 搶席或同手、舊快照、末格連四、30 秒邊界、回應遺失重送 |
| 系統介面 | 16 | D1～D4、B1～B7、F1～F5。七個線上 POST 與七張資料表均可對應，原模式與健康探針沿用既有入口 |
| 技術決定 | 5 | research.md §1～5 及 techstack.md。比對部署、身分與同步、交易、時鐘與排程、測試隔離 |
| 憲法規則 | 5 | .agents/constitution/shared.md Rule 1、skills/implement/code.md Rule 1～4，兩檔皆已讀。Java 分層及 Vue script setup 符合。缺 notification/，本輪無通知介面 |
| 任務 | 143 | T001～T143 依來源與實作逐項比對，沿用第一輪對照索引。包含 Phase 7。 |
| 待確認 | 1 | Notes 待確認 1 已由 ui/plan.md §4、§5 與使用者核准決定補齊 |
| 前一輪缺口 | 0 | 見下列重新確認及本輪缺口表 |

程式範圍：和第 1 輪相同。搜尋關鍵字與歸屬同第一輪，新增 0 檔。

前一輪缺口的重新確認：

- 第 3 輪無遺留缺口。重新比對 G14～G25 的實作、143 個任務與 Step 10 修正。
- `connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java:100-110` 集中開局與暫停判定，Board.java:11、Game.java:6 負責欄位及手數界線。
- `connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java:585-610` 保留拒絕回執，793-802 延後已逾時者離房的裁定。對照 OnlineRoomHttpIT.java:440、925。
- `connect-four/frontend/src/components/OnlineRoom.vue:172-183` 在無明確拒絕時保留聊天操作碼。對照 online-game.spec.js:459 的 502 回應遺失重送。

### 缺口

| ID | 缺口類型 | 嚴重度 | 來源 | 證據 | 剩餘工作 | 處理 |
|---|---|---|---|---|---|---|

### 下一步

本輪不執行 `tasks` 附加模式，無須再次執行 `converge`。

## 第 5 輪

- **日期**：2026-12-13
- **評估狀態**：HEAD `89470b1`，工作目錄乾淨。沿用首輪 review_base。靜態對照，未執行測試。
- **結果**：已收斂（附加任務 0、上游缺口 0、不處理 0）

### 檢查範圍

| 項目 | 數量 | 說明 |
|---|---|---|
| 功能需求 | 16 | FR-001～016，含 Step 7 更新及 Step 8 D 類移交 |
| 非功能需求 | 1 | NFR-001，NF-01 有 10 手雙頁量測與 2 秒判定 |
| 成功標準 | 5 | SC-001～005，無排除。對照 FE-01、NF-01、BE-12、DB-03、BE-23、FE-03、BE-30、FE-04 |
| User Story 情境 | 15 | US1 6、US2 6、US3 3 |
| Edge Case | 5 | 搶席或同手、舊快照、末格連四、30 秒邊界、回應遺失重送 |
| 系統介面 | 16 | D1～D4、B1～B7、F1～F5。七個線上 POST 與七張資料表均可對應，原模式與健康探針沿用既有入口 |
| 技術決定 | 5 | research.md §1～5 及 techstack.md。比對部署、身分與同步、交易、時鐘與排程、測試隔離 |
| 憲法規則 | 5 | .agents/constitution/shared.md Rule 1、skills/implement/code.md Rule 1～4，兩檔皆已讀。Java 分層及 Vue script setup 符合。缺 notification/，本輪無通知介面 |
| 任務 | 143 | T001～T143 依來源與實作逐項比對，沿用第一輪對照索引。包含 Phase 7 及 FE-04 補充情境。 |
| 待確認 | 1 | Notes 待確認 1 已由 ui/plan.md §4、§5 與使用者核准決定補齊 |
| 前一輪缺口 | 0 | 見下列重新確認及本輪缺口表 |

程式範圍：和第 1 輪相同。搜尋關鍵字與歸屬同第一輪，新增 0 檔。

前一輪缺口的重新確認：

- 第 4 輪無遺留缺口。沿用第 4 輪的行為對照，重新核對所有來源。`connect-four/frontend/src/components/OnlineChat.vue:10-25` 逐層取回範本文字，`connect-four/frontend/e2e/online/online-game.spec.js:478-487` 核對內容、順序與無標籤的顯示。

### 缺口

| ID | 缺口類型 | 嚴重度 | 來源 | 證據 | 剩餘工作 | 處理 |
|---|---|---|---|---|---|---|

### 下一步

本輪不執行 `tasks` 附加模式，無須再次執行 `converge`。

## 第 6 輪

- **日期**：2026-12-13
- **評估狀態**：HEAD `ef8b07b`，工作目錄乾淨。沿用首輪 review_base。靜態對照，未執行測試。
- **結果**：已收斂（附加任務 0、上游缺口 0、不處理 0）

### 檢查範圍

| 項目 | 數量 | 說明 |
|---|---|---|
| 功能需求 | 16 | FR-001～016，含 Step 7 更新及 Step 8 D 類移交 |
| 非功能需求 | 1 | NFR-001，NF-01 有 10 手雙頁量測與 2 秒判定 |
| 成功標準 | 5 | SC-001～005，無排除。對照 FE-01、NF-01、BE-12、DB-03、BE-23、FE-03、BE-30、FE-04 |
| User Story 情境 | 15 | US1 6、US2 6、US3 3 |
| Edge Case | 5 | 搶席或同手、舊快照、末格連四、30 秒邊界、回應遺失重送 |
| 系統介面 | 16 | D1～D4、B1～B7、F1～F5。七個線上 POST 與七張資料表均可對應，原模式與健康探針沿用既有入口 |
| 技術決定 | 5 | research.md §1～5 及 techstack.md。比對部署、身分與同步、交易、時鐘與排程、測試隔離 |
| 憲法規則 | 5 | .agents/constitution/shared.md Rule 1、skills/implement/code.md Rule 1～4，兩檔皆已讀。Java 分層及 Vue script setup 符合。缺 notification/，本輪無通知介面 |
| 任務 | 143 | T001～T143 依來源與實作逐項比對，沿用第一輪對照索引。包含 Phase 7，重讀所有端點。 |
| 待確認 | 1 | Notes 待確認 1 已由 ui/plan.md §4、§5 與使用者核准決定補齊 |
| 前一輪缺口 | 0 | 見下列重新確認及本輪缺口表 |

程式範圍：和第 1 輪相同。搜尋關鍵字與歸屬同第一輪，新增 0 檔。

前一輪缺口的重新確認：

- 第 5 輪無遺留缺口。重新核對 006，包含 FR-016 的拒絕與競爭情境。`connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java:261-306` 以回執主鍵處理競爭，541-549 先核對請求摘要再還原原始拒絕。`connect-four/backend/src/test/java/tw/connectfour/online/OnlineRoomHttpIT.java:52-98` 包含跨房、併發及失敗後補位。
- 依 `contracts/openapi.yaml:7` 的有效輸入限制及第 198 行，空白訊息在房內拒絕，失席後由房外限制優先處理，兩次皆無寫入。對照 OnlineRoomHttpIT.java:1223-1233。

### 缺口

| ID | 缺口類型 | 嚴重度 | 來源 | 證據 | 剩餘工作 | 處理 |
|---|---|---|---|---|---|---|

### 下一步

本輪不執行 `tasks` 附加模式，無須再次執行 `converge`。

## 第 7 輪

- **日期**：2026-12-13
- **評估狀態**：HEAD `5a6af02`，工作目錄乾淨。沿用首輪 review_base。靜態對照，未執行測試。
- **結果**：已收斂（附加任務 0、上游缺口 0、不處理 0）

### 檢查範圍

| 項目 | 數量 | 說明 |
|---|---|---|
| 功能需求 | 16 | FR-001～016，含 Step 7 更新及 Step 8 D 類移交 |
| 非功能需求 | 1 | NFR-001，NF-01 有 10 手雙頁量測與 2 秒判定 |
| 成功標準 | 5 | SC-001～005，無排除。對照 FE-01、NF-01、BE-12、DB-03、BE-23、FE-03、BE-30、FE-04 |
| User Story 情境 | 15 | US1 6、US2 6、US3 3 |
| Edge Case | 5 | 搶席或同手、舊快照、末格連四、30 秒邊界、回應遺失重送 |
| 系統介面 | 16 | D1～D4、B1～B7、F1～F5。七個線上 POST 與七張資料表均可對應，原模式與健康探針沿用既有入口 |
| 技術決定 | 5 | research.md §1～5 及 techstack.md。比對部署、身分與同步、交易、時鐘與排程、測試隔離 |
| 憲法規則 | 5 | .agents/constitution/shared.md Rule 1、skills/implement/code.md Rule 1～4，兩檔皆已讀。Java 分層及 Vue script setup 符合。缺 notification/，本輪無通知介面 |
| 任務 | 143 | T001～T143 依來源與實作逐項比對，沿用第一輪對照索引。含 G14～G25 對照及 FE-03 的無回應情境。 |
| 待確認 | 1 | Notes 待確認 1 已由 ui/plan.md §4、§5 與使用者核准決定補齊 |
| 前一輪缺口 | 0 | 見下列重新確認及本輪缺口表 |

程式範圍：和第 1 輪相同。搜尋關鍵字與歸屬同第一輪，新增 0 檔。

前一輪缺口的重新確認：

- 第 6 輪無遺留缺口。複核 FR-009 與既有全範圍。`connect-four/frontend/src/onlineGameApi.js:8-23` 限定同步請求與讀取回應時間，僅以 apiCode 表示明確業務錯誤。`connect-four/frontend/e2e/online/online-game.spec.js:488-500` 攔住一次報到，確認停用、重連提示、原盤及原回合。

### 缺口

| ID | 缺口類型 | 嚴重度 | 來源 | 證據 | 剩餘工作 | 處理 |
|---|---|---|---|---|---|---|

### 下一步

本輪不執行 `tasks` 附加模式，無須再次執行 `converge`。
