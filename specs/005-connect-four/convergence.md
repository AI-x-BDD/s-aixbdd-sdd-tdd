# 收斂評估：四子棋 MVP

- **spec 目錄**：`specs/005-connect-four/`
- **程式目錄**：`connect-four/`
- **輪次**：5

## 第 1 輪

- **日期**：2026-12-13
- **評估狀態**：程式為 commit `45f0a6a`，工作目錄有未提交的進度、QA 截圖和提示詞資料
- **結果**：有缺口（附加任務 2、上游缺口 0、不處理 0）

### 檢查範圍

| 項目 | 數量 | 說明 |
|---|---|---|
| 功能需求 | 10 | FR-001～FR-010。核對開局、規則、選欄、動態提示、終局及重開 |
| 非功能需求 | 0 | spec 無獨立 NFR |
| 成功標準 | 3 | SC-001～SC-003。無排除項目 |
| User Story 情境 | 21 | US1 共 7 項，US2 共 14 項 |
| Edge Case | 4 | 滿欄、滿盤且連四、雙重威脅、結束後落子 |
| 系統介面 | 6 | F1～F3、B1～B3。健康探針另由 T004 和研究 §5 要求 |
| 技術決定 | 5 | 研究 §1～§5。有分層、單頁、閒置期限、REST 與代理、測試設定 |
| 憲法規則 | 5 | 共用語言 1 條與實作 4 條。沒有略過憲法檔 |
| 任務 | 97 | 逐項對照 T001～T097 至實作、對應測試與環境設定 |
| 待確認 | 0 | Notes 無未定事項 |

程式範圍依 `plan.md` 的 Source Code 及任務引用核對。

- 後端：`connect-four/backend/pom.xml`、`src/main/resources/application.properties`、`ConnectFourApplication.java`、`controller/{GameController,HealthController}.java`、`domain/{Board,Game,Participant,RobotStrategy}.java`、`service/GameService.java`。Java 路徑以 `src/main/java/tw/connectfour/` 為根。
- 前端：`connect-four/frontend/` 的 `index.html`、`package.json`、`package-lock.json`、`vite.config.js`、`playwright.config.js`、`src/{main.js,App.vue,gameApi.js,components/GameBoard.vue}`。
- 測試：`connect-four/backend/src/test/java/tw/connectfour/{ApplicationSmokeTest,BoardTest,GameTest,GameHttpTest,RobotStrategyTest}.java`、`connect-four/frontend/e2e/{game,smoke}.spec.js`。另查 `connect-four/.gitignore`。
- 文件：`ui/index.html` 只定位對照片段。`contracts/openapi.yaml` 核對 B1～B3 的路徑、operationId、回應與欄位。本功能沒有資料或通知端點，無 `data/`、`notification/`。
- 搜尋關鍵字：`createGame`（B1）、`getGame`（B2）、`playMove`（B3）。關鍵字搜尋命中 controller、HTTP 測試、App 和 API client，都在原程式範圍。

需求與任務對照：

- T001～T006 依 Maven POM、Vite／Playwright 設定、ignore、兩個健康檢查測試及後端啟動入口對照。T097 依兩端完整測試入口與 JaCoCo verify 設定對照。
- T007～T036 對照 `Board.java:13`、`Game.java:25` 的重力、輪替、滿欄、四個連線方向、和局與勝出優先順序，以及 `BoardTest.java:15`、`GameTest.java:17` 起各自的 BE-01～10。
- T037～T054 對照 `GameController.java:29`、`GameService.java:39` 的建立、讀取、落點快照與三種 409，以及 `GameHttpTest.java:29` 起的 BE-11～16。OpenAPI 的衝突由 POST 回傳 409，GET 回傳 200 快照。
- T055～T069 對照 `App.vue:128` 的模式、玩家卡、重新開局、終局與全新頁面狀態，及 `GameBoard.vue:27` 的預覽與落子。逐組對照 `game.spec.js:28` 起 FE-01～05 的斷言。
- T070～T087 對照 `RobotStrategy.java:10` 的勝著、堵截、固定欄序與雙重威脅，以及 `GameService.java:55` 的兩手回應和終局停止。確認 `RobotStrategyTest.java:21` 與 `GameHttpTest.java:185` 起 BE-17～22。
- T088～T096 對照 `App.vue:69` 的順序套用落點、機器人狀態、模式切換、兩種結果與再玩，及 `game.spec.js:274` 起 FE-06～08。F1～F3 入口位於 `App.vue:128`、`:144`、`:173`。B1～B3 位於 `GameController.java:29`、`:36`、`:41`。

### 缺口

| ID | 缺口類型 | 嚴重度 | 來源 | 證據 | 剩餘工作 | 處理 |
|---|---|---|---|---|---|---|
| G1 | 部分 | MEDIUM | FR-004、FR-007；`ui/plan.md` §3.3 A2、§4 滿欄 | `connect-four/frontend/src/components/GameBoard.vue:16-20` 找不到滿欄空位，但 `:82` 仍套用欄反白 | 滿欄取消反白，仍可按欄並得到滿欄回饋。驗證空欄的正常預覽 | 附加任務 |
| G2 | 部分 | LOW | FR-002、FR-007；`spec.md` 範圍；`ui/plan.md` §2、§5 雙重威脅 | `connect-four/frontend/src/App.vue:144-179` 直接由標題進入棋盤，玩家卡顯示手數，但缺少玩法、落點說明與機器人模式的「輪到你下」；`ui/index.html:186`、`:210` 有提示文案 | 依設計補一句玩法、右側落點說明與機器人模式的訪客回合文字 | 附加任務 |

### 下一步

1. 執行 `tasks` 附加模式，將 G1、G2 加入 Convergence Phase。
2. 執行 `implement`，只跑新增的 Phase。
3. 再執行 `converge`。

## 第 2 輪

- **日期**：2026-12-13
- **評估狀態**：程式為 commit `db3a329`，工作目錄有未提交的評估、進度、QA 截圖與提示詞資料
- **結果**：已收斂（附加任務 0、上游缺口 0、不處理 0）

### 檢查範圍

| 項目 | 數量 | 說明 |
|---|---|---|
| 功能需求 | 10 | FR-001～FR-010。重新核對 FR-002、FR-004、FR-007 與兩模式畫面 |
| 非功能需求 | 0 | spec 無獨立 NFR |
| 成功標準 | 3 | SC-001～SC-003。無排除項目 |
| User Story 情境 | 21 | US1 共 7 項，US2 共 14 項 |
| Edge Case | 4 | 滿欄、滿盤且連四、雙重威脅、結束後落子 |
| 系統介面 | 6 | F1～F3、B1～B3。三個路由與操作名稱一致，無新增端點 |
| 技術決定 | 5 | 研究 §1～§5 |
| 憲法規則 | 5 | 共用語言 1 條與實作 4 條。沒有略過憲法檔 |
| 任務 | 99 | 對照第 1 輪 T001～T097 的程式位置與差異，並核對新增 T098、T099 的程式及斷言 |
| 待確認 | 0 | Notes 無未定事項 |
| 前一輪缺口 | 2 | G1、G2 重新確認後已修正 |

程式範圍和第 1 輪相同。重新搜尋 `createGame`（B1）、`getGame`（B2）、`playMove`（B3），命中四個原有檔案。

前一輪缺口的重新確認：

- G1：`connect-four/frontend/src/components/GameBoard.vue:82` 同時檢查目前欄和合法落點，欄號底色也依 `:167` 的預覽條件顯示。`connect-four/frontend/e2e/game.spec.js:221-229` 在兩模式核對滿欄無反白與虛線圈、拒絕訊息、盤面和回合，以及可另選合法欄。
- G2：`connect-four/frontend/src/App.vue:147` 及 `:179-185` 顯示玩法及落點說明，`:169-172` 顯示機器人模式訪客的回合文字。`connect-four/frontend/e2e/game.spec.js:17-20`、`:43`、`:306`、`:329-332` 核對兩模式文案和機器人堵截後的訪客卡。

### 缺口

| ID | 缺口類型 | 嚴重度 | 來源 | 證據 | 剩餘工作 | 處理 |
|---|---|---|---|---|---|---|

### 下一步

進入固定基準的程式碼審查。這一版不需要再附加任務或重跑收斂。

## 第 3 輪

- **日期**：2026-12-13
- **評估狀態**：程式為 commit `e56b6ed`，工作目錄有未提交的評估、進度、QA 截圖與提示詞資料
- **結果**：已收斂（附加任務 0、上游缺口 0、不處理 0）

### 檢查範圍

| 項目 | 數量 | 說明 |
|---|---|---|
| 功能需求 | 10 | FR-001～FR-010。重驗規則分層、落子輸入與混合輸入的預覽 |
| 非功能需求 | 0 | spec 無獨立 NFR |
| 成功標準 | 3 | SC-001～SC-003。無排除項目 |
| User Story 情境 | 21 | US1 共 7 項，US2 共 14 項，包括 US2 情境 10 的鍵盤與滑鼠 |
| Edge Case | 4 | 滿欄、滿盤且連四、雙重威脅、結束後落子 |
| 系統介面 | 6 | F1～F3、B1～B3。三個路由與操作名稱一致，無新增端點 |
| 技術決定 | 5 | 研究 §1～§5。B3 輸入維持 REST/JSON，領域類別維持 Spring 無關 |
| 憲法規則 | 5 | 共用語言 1 條與實作 4 條。沒有略過憲法檔 |
| 任務 | 99 | 逐組重查第 1 輪案例對應位置與第 2 輪新增任務。比對第 2 輪後改動的 10 個程式及測試檔案，下方列出重新確認的位置 |
| 待確認 | 0 | Notes 無未定事項 |
| 前一輪缺口 | 0 | 第 2 輪無缺口。重新檢查第 1 輪 G1、G2 及審查修正 |

程式範圍和第 1 輪相同。重查 `createGame`（B1）、`getGame`（B2）、`playMove`（B3），命中四個原有檔案。

前一輪缺口的重新確認：

- 第 2 輪無缺口。第 1 輪 G1 的可落點檢查仍在 `connect-four/frontend/src/components/GameBoard.vue:82`，G2 的三項提示仍在 `connect-four/frontend/src/App.vue:147`、`:171`、`:182`。
- T007～T036、T070～T087 的規則與機器人選欄由 `Board.java:11-22`、`Game.java:27-29` 與 `RobotStrategy.java:10-31` 共用領域計算。HTTP 以 `GameController.java:45-46` 引用棋盤及手數常數。`GameService.java:67-74` 仍在同一請求內依結果決定是否回手。
- T043～T045 的 B3 落子欄與回合採 `GameController.java:50-56` 的精確整數判斷及 `application.properties:3` 的精確小數解析。`GameHttpTest.java:108-147` 核對 JSON 整數的兩種表示、拒絕不合法數值，以及不合法請求後的快照。
- T058～T060 和 T098 的鍵盤焦點、指標按下及滿欄預覽，對照 `connect-four/frontend/src/components/GameBoard.vue:15-25`、`:82-88`，以及 `connect-four/frontend/e2e/game.spec.js:135-198`、`:243-252` 的斷言。焦點仍在鍵盤欄時，指標移動保留該欄預覽。指標按下時改採該次指標的欄。

### 缺口

| ID | 缺口類型 | 嚴重度 | 來源 | 證據 | 剩餘工作 | 處理 |
|---|---|---|---|---|---|---|

### 下一步

以同一基準審查修正後的版本。這一版不需要再附加任務或重跑收斂。

## 第 4 輪

- **日期**：2026-12-13
- **評估狀態**：程式為 commit `5f62483`，工作目錄有未提交的評估、進度、QA 截圖、決策紀錄與提示詞資料
- **結果**：已收斂（附加任務 0、上游缺口 0、不處理 0）

### 檢查範圍

| 項目 | 數量 | 說明 |
|---|---|---|
| 功能需求 | 10 | FR-001～FR-010。重驗 B1、B3 請求資料及 FR-007 預覽 |
| 非功能需求 | 0 | spec 無獨立 NFR |
| 成功標準 | 3 | SC-001～SC-003。無排除項目 |
| User Story 情境 | 21 | US1 共 7 項，US2 共 14 項 |
| Edge Case | 4 | 滿欄、滿盤且連四、雙重威脅、結束後落子 |
| 系統介面 | 6 | F1～F3、B1～B3。無新增端點 |
| 技術決定 | 5 | 研究 §1～§5。REST 層處理 JSON，棋盤與選欄留在領域層 |
| 憲法規則 | 5 | 共用語言 1 條與實作 4 條。沒有略過憲法檔 |
| 任務 | 99 | 核對第 1～3 輪的任務證據與本輪差異。本輪影響 T037～T039、T043～T045、T058～T060、T098 的程式或測試 |
| 待確認 | 0 | Notes 無未定事項 |
| 前一輪缺口 | 0 | 第 3 輪無缺口。重新檢查第二輪 code-review 的修正 |

程式範圍和第 1 輪相同。`createGame`（B1）、`getGame`（B2）、`playMove`（B3）仍命中同四個檔案。

前一輪缺口的重新確認：

- 第 3 輪無缺口。重新比對 G1 與 G2 的程式，滿欄仍無反白，對局提示保留。
- B1、B3 依 `connect-four/backend/src/main/resources/application.properties:4` 驗證整份 JSON。單一物件後再接內容會由 `GameController.java:67-70` 回應 400。`GameHttpTest.java:55-59`、`:115-142` 覆蓋建立和落子兩個入口。精確整數處理保留在 `GameController.java:50-56`。
- FR-007 的焦點只由實際進出按鈕更新。指標進出只改變懸停欄。`connect-four/frontend/src/components/GameBoard.vue:15-20`、`:77-82` 保持預覽跟鍵盤焦點一致，滑鼠點擊仍使用所點按鈕的欄號。`connect-four/frontend/e2e/game.spec.js:147-155`、`:188-208` 驗證指標拖出再放開、滑鼠點另一欄與空白鍵確認。

### 缺口

| ID | 缺口類型 | 嚴重度 | 來源 | 證據 | 剩餘工作 | 處理 |
|---|---|---|---|---|---|---|

### 下一步

以同一基準審查修正後的版本。這一版不需要再附加任務或重跑收斂。

## 第 5 輪

- **日期**：2026-12-13
- **評估狀態**：程式為 commit `a71fc2f`，工作目錄有未提交的評估、進度、QA 截圖、決策紀錄及提示詞資料
- **結果**：已收斂（附加任務 0、上游缺口 0、不處理 0）

### 檢查範圍

| 項目 | 數量 | 說明 |
|---|---|---|
| 功能需求 | 10 | FR-001～FR-010。重驗 FR-004、FR-007 的合法欄與預覽 |
| 非功能需求 | 0 | spec 無獨立 NFR |
| 成功標準 | 3 | SC-001～SC-003。無排除項目 |
| User Story 情境 | 21 | US1 共 7 項，US2 共 14 項，包括 US2 情境 10 |
| Edge Case | 4 | 滿欄、滿盤且連四、雙重威脅、結束後落子 |
| 系統介面 | 6 | F1～F3、B1～B3；本輪只影響 F2 選欄預覽 |
| 技術決定 | 5 | 後端、單頁、對局狀態、REST 代理與測試設定同第 4 輪 |
| 憲法規則 | 5 | 共用語言 1 條與實作 4 條。沒有略過憲法檔 |
| 任務 | 99 | 對照第 1～4 輪的任務證據及本輪差異。重新檢查 T058～T060、T098，其他任務對應程式未變 |
| 待確認 | 0 | Notes 無未定事項 |
| 前一輪缺口 | 0 | 第 4 輪無缺口。重新檢查第三輪 code-review 的修正 |

程式範圍同第 1 輪。`createGame`（B1）、`getGame`（B2）、`playMove`（B3）仍命中原四個檔案。

前一輪缺口的重新確認：

- 第 4 輪無缺口。B1、B3 的 JSON 驗證與 G2 的對局提示對照第 4 輪的行號，內容一致。
- F2 的選欄規格要求指標與鍵盤均可更新預覽。`connect-four/frontend/src/components/GameBoard.vue:15-26`、`:83-89` 採既有焦點或指標欄計算預覽。若真焦點已在欄按鈕內，指標移至另一欄會同步焦點。棋盤外的焦點維持原處。原生 click 事件確認選欄。
- `connect-four/frontend/e2e/game.spec.js:144-153`、`:186-217` 斷言拖出棋盤後不落子、滑鼠查看第 5 欄預覽後落在第 5 欄、空白鍵落在指標改選的第 7 欄，以及棋盤外的焦點不變。滿欄斷言仍在 `:255-268`。

### 缺口

| ID | 缺口類型 | 嚴重度 | 來源 | 證據 | 剩餘工作 | 處理 |
|---|---|---|---|---|---|---|

### 下一步

以同一基準審查修正後的版本。這一版不需要再附加任務或重跑收斂。
