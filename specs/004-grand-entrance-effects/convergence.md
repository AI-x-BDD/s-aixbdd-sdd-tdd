# 收斂評估：大氣的封面與進場過場

- **spec 目錄**：`specs/004-grand-entrance-effects/`
- **程式目錄**：`frontend/`
- **輪次**：5

## 第 1 輪

- **日期**：2026-12-12
- **評估狀態**：程式與文件都是 commit `a2082ad`，工作目錄沒有未 commit 的變更
- **結果**：有缺口（附加任務 7、上游缺口 5、不處理 0）

### 檢查範圍

| 項目 | 數量 | 說明 |
|---|---|---|
| 功能需求 | 10 | FR-001～FR-010 |
| 非功能需求 | 4 | NFR-001～NFR-004 |
| 成功標準 | 4 | SC-001～SC-004，都是可以實作與量測的項目，沒有排除上線後指標 |
| User Story 情境 | 13 | US1 4、US2 5、US3 4 |
| Edge Case | 7 | `spec.md` Edge Cases 的 7 項 |
| 系統介面 | 4 | `plan.md` 系統介面盤點 F1～F4 |
| 技術決定 | 4 | `research.md` §1～§4 |
| 憲法規則 | 0 | `.agents/constitution/` 不存在，`shared.md` 與 `skills/implement/code.md` 都略過 |
| 任務 | 47 | T001～T047 全部已勾選；勾選不算證據，每個任務都對照程式重新確認 |
| 待確認 | 3 | `tasks.md` Notes 待確認 1～3，都還沒有上游決定 |

程式範圍（依 `plan.md` Source Code 與任務引用的路徑）：

- 前端：`frontend/src/App.jsx`、`frontend/src/App.css`、`frontend/src/EntranceEffects.jsx`、`frontend/src/EntranceEffects.css`
- 測試：`frontend/playwright.config.js`、`frontend/e2e/entrance.spec.js`、`frontend/e2e/skills.spec.js`
- 後端與資料庫：`plan.md` 寫明沿用不改，不在程式範圍；G11 只引用 `backend/src/pvp1a2b_backend/domain/rules.py` 的既有錯誤文字當證據
- 搜尋關鍵字 `intro-effect`（F1）、`code-digit`（F1）、`match-splash`（F2）、`screen-flash`（F2、F3）、`start-gate`（F3）找到的檔案都已在程式範圍內，沒有新增檔案

### 缺口

| ID | 缺口類型 | 嚴重度 | 來源 | 證據 | 剩餘工作 | 處理 |
|---|---|---|---|---|---|---|
| G1 | 部分 | HIGH | FR-010；FR-009；NFR-004；Edge Cases「動畫播放中按下暫停動效」 | `frontend/src/EntranceEffects.jsx:12-20` 的 `usePlaying` 在暫停動效後計時器照常執行，不把特效記為已結束；`:28` 與 `:60` 只依 `canAnimate(motion)` 決定是否渲染，所以在 1.6 秒或 2 秒內按「播放動效」（`frontend/src/App.jsx:531`），`:29` 與 `:63` 會重新掛上特效，閃光（`frontend/src/EntranceEffects.css:40-42`）從第一格重播；開場動畫同樣只隱藏（`frontend/src/App.jsx:14-21`、`frontend/src/EntranceEffects.jsx:41-43`）；配對時已暫停、1.6 秒內恢復，進房後才出現閃光 | 播放中按「暫停動效」時，把正在播放的開場、配對閃光或開始過場記為已結束，之後按「播放動效」不再出現；暫停狀態下配對或開局的特效也記為已結束；加測試：播放中暫停再立即恢復，特效數維持 0 | 附加任務 |
| G2 | 部分 | MEDIUM | FR-001；`research.md` §2；`ui/plan.md` §4「開場標題展開」 | `frontend/src/App.jsx:11` 的 `INTRO_MS = 1200` 在 1.2 秒移除 `intro-effect`；`frontend/src/App.css:692-694` 的 `intro-spread` 延遲 0.3 秒、長 1 秒，到 1.3 秒才結束，移除後 `h1:has(.intro-effect)` 不成立，副標題展開的最後 0.1 秒被切斷、直接跳到結束狀態；`research.md:28` 寫「標題動畫預定 1.2 秒」，`ui/plan.md:87` 寫「約 1.2 秒」 | 調整開場的 CSS 動畫，讓速度線、標題與副標題都在 1.2 秒內結束；`INTRO_MS` 維持 1200 | 附加任務 |
| G3 | 部分 | MEDIUM | `research.md` §3；NFR-001 | `research.md:46` 決定動畫只改變 `transform`、`opacity` 與 `clip-path`，`research.md:56` 的理由是不重新排版、播放期間輸入不卡頓；`frontend/src/App.css:719-724` 的 `intro-spread` 改變 `letter-spacing`（會重新排版，播放期間玩家正在輸入暱稱）；`frontend/src/App.css:711-717`、`frontend/src/EntranceEffects.css:61-67`、`:151-160` 改變 `filter` | 把開場副標題的展開改用 `transform`，把 `filter` 的模糊與發亮改用 `opacity` 與 `transform` 表現，外觀維持「咻」與「Bling」；改完後請使用者再看一次畫面，確認外觀（同 T046） | 附加任務 |
| G4 | 部分 | MEDIUM | FR-006；FR-004；`ui/plan.md` §4「欄位驗證錯誤」；§5「配對碼格式錯誤」「暱稱空白」 | `ui/plan.md:90`、`:109` 規定格式錯誤時 4 個位數格與輸入欄顯示紅框，`ui/plan.md:108` 規定暱稱空白時暱稱欄紅框；`frontend/src/App.jsx:79-86` 的配對碼欄與 `:51` 的暱稱欄都沒有設 `aria-invalid`，`:88-94` 的位數格沒有錯誤狀態；`frontend/src/App.css:224-227` 只有 `input[aria-invalid]` 的紅框，而配對碼欄在 `:216-222` 是 `opacity: 0` | 送出失敗時，為暱稱欄與 4 個配對碼位數格加上紅框，錯誤消失後移除 | 附加任務 |
| G5 | 部分 | MEDIUM | `tasks.md` 待確認 3；FR-005；`ui/plan.md` §4「配對中」 | `tasks.md:387` 暫行做法是不實作；`ui/plan.md:91` 規定送出時按鈕改為「配對中…」並停用，配對碼欄位也停用；`frontend/src/App.jsx:63-70` 送出時沒有等待中狀態，`:96` 的按鈕固定是「配對」 | 送出配對碼後到回應前，按鈕顯示「配對中…」，按鈕與配對碼欄位都停用；回應後恢復 | 附加任務 |
| G6 | 部分 | MEDIUM | `research.md` §2；FR-007；T034 | `research.md:24` 決定由 `Room` 以 `useRef` 記住上一次的 `room.status`，`tasks.md:251` 的 T034 也寫 `Room` 記住上一次的房間狀態；程式 `frontend/src/EntranceEffects.jsx:47-58` 由 `StartGate` 以 `useState` 在 render 中比對狀態，`frontend/src/App.jsx:486` 在 `Room` 內渲染它；雙方從準備中變成對戰中時都會播放，行為符合 FR-007 | 依 `research.md` §2 與 T034，把開始狀態的比對移到 `Room`，以 `useRef` 記住上一次的 `room.status`；行為不變，FE-11～FE-13 保持通過 | 附加任務 |
| G7 | 部分 | MEDIUM | `tasks.md` 待確認 3；FR-005；Edge Cases「開新房後對手才加入」；`ui/plan.md` §5「開新房後對手才加入」 | `tasks.md:387` 暫行做法是不實作；`ui/plan.md:110` 規定開房玩家看到對手加入時顯示「小晴 已加入」，但 `ui/plan.md` 與雛形 `ui/index.html` 都沒有定義這個提示何時消失；`frontend/src/App.jsx:456-466` 的房間畫面只更新玩家清單，沒有「已加入」提示 | 由 `ui-plan` 定義「已加入」提示的顯示位置與消失時機，並在雛形呈現；定義後再附加實作任務 | 上游缺口：`ui-plan` |
| G8 | 矛盾 | MEDIUM | US1 情境 4；US1 Independent Test；FR-003；`ui/plan.md` §4「離開房間回到封面」 | `spec.md:27`、`:34` 寫離開房間後「回到配對碼畫面」；`ui/plan.md:98` 寫回到封面且「暱稱欄顯示空白」，`ui/plan.md:65` 的流程圖從對戰畫面回到開場，`ui/index.html:390-397` 的 `leaveRoom` 清空暱稱並回到暱稱步驟；程式 `frontend/src/App.jsx:504-507` 只清空房間、保留玩家，`:543` 顯示配對碼畫面 | 程式照 `spec.md`。由 `ui-plan` 把 §4「離開房間回到封面」、§3.2 流程與雛形的 `leaveRoom` 改成回到配對碼畫面 | 上游缺口：`ui-plan` |
| G9 | 矛盾 | MEDIUM | `tasks.md` 待確認 2；FR-009；`ui/plan.md` §5「系統設定減少動態」 | `ui/plan.md:113` 寫減少動態時「『暫停動效』按鈕仍可按」；`research.md:34` 寫現有畫面在減少動態時隱藏這個按鈕，沿用 003 的做法；程式 `frontend/src/App.css:657-661` 在減少動態時隱藏按鈕 | 程式照 `research.md` §2。由 `ui-plan` 修正 §5「系統設定減少動態」的按鈕描述 | 上游缺口：`ui-plan` |
| G10 | 部分 | MEDIUM | `spec.md` Clarifications 2026-12-12 第 1 題；US1；FR-004 | `spec.md:15` 寫暱稱與配對碼「兩個畫面都改成大氣的封面風格」；`ui/plan.md:26` 只放大標題與配對碼位數格，沒有定義暱稱畫面的樣式；雛形 `ui/index.html:155-160` 的暱稱表單是一般面板；程式 `frontend/src/App.jsx:46-55` 的 `NicknameForm` 在本次沒有修改 | 由 `ui-plan` 定義暱稱畫面的大氣封面樣式，或確認共用的大標題已符合；有新樣式時再附加實作任務 | 上游缺口：`ui-plan` |
| G11 | 部分 | LOW | `tasks.md` 待確認 1；FR-004；`ui/plan.md` §5「暱稱空白」 | `tasks.md:385` 暫行做法是沿用既有提示；`ui/plan.md:108` 規定暱稱空白時顯示「請輸入暱稱」；`spec.md:145` 只固定配對碼格式錯誤的提示文字，暱稱只沿用規則；程式 `frontend/src/App.jsx:36-43`、`:54` 顯示後端的訊息，`backend/src/pvp1a2b_backend/domain/rules.py:14` 是「請輸入 1 到 12 個字的暱稱」 | 暱稱空白時顯示「請輸入暱稱」；暱稱 1～12 字的規則與其他錯誤的提示不變 | 附加任務 |
| G12 | 未要求 | LOW | `spec.md` Out of Scope「其他畫面的改版」 | `spec.md:140` 規定其他畫面只更換頁首標題；`frontend/src/App.css:41-49` 把 `.brand-sub` 改成粗體 900、字距 0.45em、兩層光暈，`:63-65` 的頁首縮小樣式只覆寫字級，所以房間與對戰畫面頁首的副標題也變粗、光暈變強、字距變窄 | 由 `s-specify` 決定是否把頁首副標題的樣式變動納入範圍；不納入時，再附加任務讓縮小的頁首沿用原本的粗細、字距與光暈 | 上游缺口：`s-specify` |

### 下一步

1. 依 G7、G8、G9、G10 執行 `ui-plan`，依 G12 執行 `s-specify`。
2. 執行 `tasks` 附加模式，把 G1、G2、G3、G4、G5、G6、G11 附加為新的 Convergence Phase。
3. 執行 `implement`，只跑新的 Phase。
4. 執行第 2 輪 `converge`。

## 第 2 輪

- **日期**：2026-12-12
- **評估狀態**：程式是 commit `a2082ad`，和第 1 輪相同；`spec.md`、`ui/plan.md`、`ui/index.html` 有未 commit 的變更（第 1 輪上游缺口的處理結果），`convergence.md` 尚未 commit
- **結果**：有缺口（附加任務 9、上游缺口 0、不處理 0）

### 檢查範圍

| 項目 | 數量 | 說明 |
|---|---|---|
| 功能需求 | 10 | FR-001～FR-010 |
| 非功能需求 | 4 | NFR-001～NFR-004 |
| 成功標準 | 4 | SC-001～SC-004，沒有排除上線後指標 |
| User Story 情境 | 13 | US1 4、US2 5、US3 4 |
| Edge Case | 7 | `spec.md` Edge Cases 的 7 項 |
| 系統介面 | 4 | 和第 1 輪相同 |
| 技術決定 | 4 | `research.md` §1～§4，和第 1 輪相同 |
| 憲法規則 | 0 | `.agents/constitution/` 不存在，`shared.md` 與 `skills/implement/code.md` 都略過 |
| 任務 | 47 | T001～T047 全部已勾選；勾選不算證據，每個任務都對照程式重新確認 |
| 待確認 | 3 | 待確認 2 已由 `ui/plan.md:115` 決定；待確認 1、3 的做法已由 `ui/plan.md` 定義，程式還沒做到，分別是 G21 與 G17、G19 的來源 |
| 前一輪缺口 | 12 | G8、G9、G12 已解決；G1～G6、G11 程式沒有變更，改由 G13～G18、G21 處理；G7、G10 的上游已定義，改由 G19、G20 處理 |

程式範圍：和第 1 輪相同。搜尋關鍵字 `intro-effect`（F1）、`code-digit`（F1）、`match-splash`（F2）、`screen-flash`（F2、F3）、`start-gate`（F3）找到的檔案都已在程式範圍內，沒有新增檔案。

前一輪缺口的重新確認：

- G8：`ui/plan.md:66`、`:80`、`:100`、`:117` 與 `ui/index.html:408` 的 `leaveRoom` 已改成離開房間後回到配對碼步驟並保留暱稱，和 `spec.md:35` 及程式 `frontend/src/App.jsx:504-507`、`:543` 一致。
- G9：`ui/plan.md:115` 已改成減少動態時隱藏「暫停動效」按鈕，和 `research.md:34` 及程式 `frontend/src/App.css:657-661` 一致。
- G12：`spec.md:18` 的 Clarifications 與 `spec.md:141` 的 Out of Scope 已把頁首副標題的粗細、字距與光暈納入範圍，和 `frontend/src/App.css:41-49`、`:63-65` 一致。

### 缺口

| ID | 缺口類型 | 嚴重度 | 來源 | 證據 | 剩餘工作 | 處理 |
|---|---|---|---|---|---|---|
| G13 | 部分 | HIGH | 第 1 輪 G1；FR-010；FR-009；NFR-004 | 程式沒有變更：`frontend/src/EntranceEffects.jsx:12-20` 的 `usePlaying` 在暫停動效後計時器照常執行；`:28` 與 `:60` 只依 `canAnimate(motion)` 決定是否渲染，1.6 秒或 2 秒內按「播放動效」（`frontend/src/App.jsx:531`）時，`:29` 與 `:63` 重新掛上特效，閃光（`frontend/src/EntranceEffects.css:40-42`）從第一格重播；開場動畫同樣只隱藏（`frontend/src/App.jsx:14-21`、`frontend/src/EntranceEffects.jsx:41-43`） | 播放中按「暫停動效」時，把正在播放的開場、配對閃光或開始過場記為已結束，之後按「播放動效」不再出現；暫停狀態下配對或開局的特效也記為已結束；加測試：播放中暫停再立即恢復，特效數維持 0 | 附加任務 |
| G14 | 部分 | MEDIUM | 第 1 輪 G2；FR-001；`research.md` §2；`ui/plan.md` §4「開場標題展開」 | 程式沒有變更：`frontend/src/App.jsx:11` 的 `INTRO_MS = 1200`；`frontend/src/App.css:692-694` 的 `intro-spread` 到 1.3 秒才結束，最後 0.1 秒被切斷；`research.md:28` 寫「預定 1.2 秒」，`ui/plan.md:88` 寫「約 1.2 秒」 | 調整開場的 CSS 動畫，讓速度線、標題與副標題都在 1.2 秒內結束；`INTRO_MS` 維持 1200 | 附加任務 |
| G15 | 部分 | MEDIUM | 第 1 輪 G3；`research.md` §3；NFR-001 | 程式沒有變更：`research.md:46` 決定動畫只改變 `transform`、`opacity` 與 `clip-path`；`frontend/src/App.css:719-724` 改變 `letter-spacing`，`frontend/src/App.css:711-717`、`frontend/src/EntranceEffects.css:61-67`、`:151-160` 改變 `filter` | 把開場副標題的展開改用 `transform`，把 `filter` 的模糊與發亮改用 `opacity` 與 `transform` 表現，外觀維持「咻」與「Bling」；改完後請使用者再看一次畫面，確認外觀（同 T046） | 附加任務 |
| G16 | 部分 | MEDIUM | 第 1 輪 G4；FR-006；FR-004；`ui/plan.md` §4「欄位驗證錯誤」；§5「配對碼格式錯誤」「暱稱空白」 | 程式沒有變更：`ui/plan.md:91`、`:111` 規定配對碼格式錯誤時 4 個位數格與輸入欄紅框，`ui/plan.md:110` 規定暱稱空白時暱稱欄紅框；`frontend/src/App.jsx:51` 與 `:79-86` 都沒有設 `aria-invalid`，`:88-94` 的位數格沒有錯誤狀態 | 送出失敗時，為暱稱欄與 4 個配對碼位數格加上紅框，錯誤消失後移除 | 附加任務 |
| G17 | 部分 | MEDIUM | 第 1 輪 G5；`tasks.md` 待確認 3；FR-005；`ui/plan.md` §4「配對中」 | 程式沒有變更：`ui/plan.md:92` 規定送出時按鈕改為「配對中…」並停用，配對碼欄位也停用；`frontend/src/App.jsx:63-70` 送出時沒有等待中狀態，`:96` 的按鈕固定是「配對」 | 送出配對碼後到回應前，按鈕顯示「配對中…」，按鈕與配對碼欄位都停用；回應後恢復 | 附加任務 |
| G18 | 部分 | MEDIUM | 第 1 輪 G6；`research.md` §2；FR-007；T034 | 程式沒有變更：`research.md:24` 與 `tasks.md:251` 由 `Room` 以 `useRef` 記住上一次的 `room.status`；程式 `frontend/src/EntranceEffects.jsx:47-58` 由 `StartGate` 以 `useState` 在 render 中比對 | 依 `research.md` §2 與 T034，把開始狀態的比對移到 `Room`，以 `useRef` 記住上一次的 `room.status`；行為不變，FE-11～FE-13 保持通過 | 附加任務 |
| G19 | 部分 | MEDIUM | 第 1 輪 G7；`tasks.md` 待確認 3；FR-005；Edge Cases「開新房後對手才加入」；`ui/plan.md` §4「對手已加入」 | `ui/plan.md:95`、`:112` 已定義：對手加入時，玩家卡下方的提示列顯示「小晴 已加入」，3 秒後換回「等待雙方準備」，不閃光、不播放過場；程式 `frontend/src/App.jsx:456-466` 的房間畫面只更新玩家清單，沒有「已加入」提示 | 開房玩家看到對手加入（輪詢帶來的變化）時，在提示列顯示「<對手暱稱> 已加入」3 秒，再換回原本的提示；不觸發配對閃光 | 附加任務 |
| G20 | 部分 | MEDIUM | 第 1 輪 G10；`spec.md` Clarifications 第 1 題；FR-004；`ui/plan.md` §2、§4「輸入暱稱」 | `ui/plan.md:42` 已定義大字暱稱欄：高 72px、字級約 1.8rem、文字置中、青色光暈與 HUD 角框，聚焦時邊框轉洋紅，「進入平臺」按鈕同寬；`ui/plan.md:89` 的「輸入暱稱」狀態也照此呈現；程式 `frontend/src/App.jsx:46-55` 的 `NicknameForm` 仍是一般欄位，`frontend/src/App.css` 沒有暱稱欄的大字樣式 | 依 `ui/plan.md` §2 為暱稱欄加上大字樣式，保留「暱稱」標籤，現有測試的 `getByLabel('暱稱')` 不受影響；改完後請使用者再看一次畫面 | 附加任務 |
| G21 | 部分 | LOW | 第 1 輪 G11；`tasks.md` 待確認 1；FR-004；`ui/plan.md` §5「暱稱空白」 | 程式沒有變更：`ui/plan.md:110` 規定暱稱空白時顯示「請輸入暱稱」；`spec.md:146` 只固定配對碼格式錯誤的提示文字；程式 `frontend/src/App.jsx:36-43`、`:54` 顯示後端的訊息，`backend/src/pvp1a2b_backend/domain/rules.py:14` 是「請輸入 1 到 12 個字的暱稱」 | 暱稱空白時顯示「請輸入暱稱」；暱稱 1～12 字的規則與其他錯誤的提示不變 | 附加任務 |

### 下一步

1. 執行 `tasks` 附加模式，把 G13～G21 附加為新的 Convergence Phase。
2. 執行 `implement`，只跑新的 Phase。
3. 執行第 3 輪 `converge`。

## 第 3 輪

- **日期**：2026-12-12
- **評估狀態**：程式是 commit `3bbd231`（Phase 7 的 T048～T060 已 commit）；`spec.md`、`ui/plan.md`、`ui/index.html` 有未 commit 的變更（第 1 輪上游缺口的處理結果），`convergence.md` 尚未 commit
- **結果**：已收斂（附加任務 0、上游缺口 0、不處理 0）

### 檢查範圍

| 項目 | 數量 | 說明 |
|---|---|---|
| 功能需求 | 10 | FR-001～FR-010 |
| 非功能需求 | 4 | NFR-001～NFR-004 |
| 成功標準 | 4 | SC-001～SC-004，沒有排除上線後指標 |
| User Story 情境 | 13 | US1 4、US2 5、US3 4 |
| Edge Case | 7 | `spec.md` Edge Cases 的 7 項 |
| 系統介面 | 4 | 和第 1 輪相同 |
| 技術決定 | 4 | `research.md` §1～§4，和第 1 輪相同 |
| 憲法規則 | 0 | `.agents/constitution/` 不存在，`shared.md` 與 `skills/implement/code.md` 都略過 |
| 任務 | 60 | T001～T060 全部已勾選；勾選不算證據，T048～T060 逐一對照程式，T001～T047 對照 Phase 7 修改後的程式 |
| 待確認 | 3 | 待確認 1～3 都已有上游決定（`ui/plan.md:92`、`:95`、`:110`、`:115`），程式已照做 |
| 前一輪缺口 | 9 | G13～G21 重新確認後都已沒有缺口 |

程式範圍：和第 1 輪相同，另加入 T060 修改的 `frontend/e2e/input-rules.spec.js`。搜尋關鍵字 `intro-effect`（F1）、`code-digit`（F1）、`match-splash`（F2）、`screen-flash`（F2、F3）、`start-gate`（F3）找到的檔案都已在程式範圍內，沒有新增檔案。

前一輪缺口的重新確認：

- G13：`frontend/src/EntranceEffects.jsx:13-15` 的 `usePlaying` 在不能播放動畫時把這一次記為已結束，`:26`、`:31`、`:51`、`:54` 依它決定是否渲染；`frontend/src/App.jsx:17-19` 的 `useIntro` 在暫停動效時結束開場；`frontend/e2e/entrance.spec.js:424` 的測試驗證暫停再恢復時 `match-splash`、`screen-flash`、`start-gate` 都不再出現。
- G14：`frontend/src/App.css:726` 的 `intro-spread` 延遲 0.3 秒、長 0.85 秒，1.15 秒結束，在 `frontend/src/App.jsx:13` 的 `INTRO_MS = 1200` 之前，符合 `research.md:28` 與 `ui/plan.md:88`。
- G15：`frontend/src/App.css:744-757` 的 `intro-expand`、`intro-spread` 與 `frontend/src/EntranceEffects.css:61`、`:151` 的 `splash-in`、`gate-bling` 只改變 `transform` 與 `opacity`，兩個檔案的 `@keyframes` 已沒有 `filter` 與 `letter-spacing`，符合 `research.md:46`；使用者已在 T052 確認外觀。
- G16：`frontend/src/App.jsx:71`、`:118` 在送出失敗時設 `aria-invalid`，`:122` 為位數格加上錯誤狀態；`frontend/src/App.css:207`、`:243` 顯示紅框，符合 `ui/plan.md:91`、`:110`、`:111`。
- G17：`frontend/src/App.jsx:85-86` 記錄配對中狀態，`:119` 停用配對碼欄，`:130-131` 的按鈕顯示「配對中…」並停用，符合 `ui/plan.md:92`。
- G18：`frontend/src/App.jsx:463-470` 由 `Room` 以 `useRef` 記住上一次的 `room.status`，從 `preparing` 變成 `playing` 時記一次開局，`:552` 把結果傳給 `StartGate`，符合 `research.md:24`。
- G19：`frontend/src/App.jsx:475-489` 在同一間房的玩家由 1 位變成 2 位時記下對手暱稱，3 秒後移除（`:12`），`:526` 在玩家清單下方顯示「<對手暱稱> 已加入」，不觸發配對閃光，符合 `ui/plan.md:95`、`:112`。雛形換回的「等待雙方準備」是雛形的房間文字；`ui/plan.md` §1 規定準備畫面沿用既有版面，程式提示列下方的「請等對手準備好再開始」照常顯示，不另列缺口。
- G20：`frontend/src/App.jsx:65` 的暱稱欄使用 `nick-input`，`frontend/src/App.css:187-210` 定義高 72px、字級 1.8rem、置中、光暈、角框與聚焦洋紅邊框，符合 `ui/plan.md:42`、`:89`；使用者已在 T058 確認外觀。
- G21：`frontend/src/App.jsx:44-48` 在暱稱沒有輸入任何文字時不送出並顯示「請輸入暱稱」，符合 `ui/plan.md:110`；`frontend/e2e/input-rules.spec.js:30` 已改為預期「請輸入暱稱」。

### 缺口

| ID | 缺口類型 | 嚴重度 | 來源 | 證據 | 剩餘工作 | 處理 |
|---|---|---|---|---|---|---|

### 下一步

1. 已收斂，不需要再執行 `converge`。
2. 本輪沒有「附加任務」，不執行 `tasks` 附加模式。

## 第 4 輪

- **日期**：2026-12-12
- **評估狀態**：程式是 commit `a1161d5`，和第 3 輪相同；`ui/plan.md`、`ui/index.html` 有未 commit 的變更（code review 後以 `ui-plan` 修改）
- **結果**：有缺口（附加任務 1、上游缺口 2、不處理 0）

### 檢查範圍

| 項目 | 數量 | 說明 |
|---|---|---|
| 功能需求 | 10 | FR-001～FR-010 |
| 非功能需求 | 4 | NFR-001～NFR-004 |
| 成功標準 | 4 | SC-001～SC-004，沒有排除上線後指標 |
| User Story 情境 | 13 | US1 4、US2 5、US3 4 |
| Edge Case | 7 | `spec.md` Edge Cases 的 7 項 |
| 系統介面 | 4 | 和第 1 輪相同 |
| 技術決定 | 4 | `research.md` §1～§4，和第 1 輪相同 |
| 憲法規則 | 0 | `.agents/constitution/` 不存在，`shared.md` 與 `skills/implement/code.md` 都略過 |
| 任務 | 60 | T001～T060 全部已勾選；程式和第 3 輪相同，依修改後的 `ui/plan.md` 重新對照 |
| 待確認 | 3 | 待確認 1～3 都已有上游決定，程式已照做 |
| 前一輪缺口 | 0 | 第 3 輪沒有缺口 |
| code review 項目 | 3 | 配對閃光底下看得到房間列為 G22；只有空白的暱稱列為 G23；動畫中途切換作業系統減少動態不列為缺口：FR-009 與 Edge Cases 只規定設定已開啟時不播放，FR-010 只規定按「暫停動效」時立即結束，`spec.md` 沒有規定播放途中改變作業系統設定的行為，且 `frontend/src/EntranceEffects.css:38`、`:127` 的動畫在設定改變時即停止，特效層在下一次重繪（最多一次輪詢 500 毫秒）時移除 |

程式範圍：和第 3 輪相同。搜尋關鍵字 `intro-effect`（F1）、`code-digit`（F1）、`match-splash`（F2）、`screen-flash`（F2、F3）、`start-gate`（F3）找到的檔案都已在程式範圍內，沒有新增檔案。

本輪文件修改的確認：

- `ui/plan.md:96`、`:113` 已改為「已加入」提示 3 秒後消失、準備畫面原本的提示照常顯示，和程式 `frontend/src/App.jsx:475-489`、`:526` 及 `:207-208` 一致。
- `ui/plan.md:43` 已寫明頁首副標題的粗細、字距與光暈隨封面一起調整，和 `spec.md:18` 及程式 `frontend/src/App.css:41-49`、`:63-65` 一致。

### 缺口

| ID | 缺口類型 | 嚴重度 | 來源 | 證據 | 剩餘工作 | 處理 |
|---|---|---|---|---|---|---|
| G22 | 部分 | MEDIUM | FR-005；US2 情境 2；`ui/plan.md` §4「配對閃光過場播放中」；code review | `spec.md:68` 規定閃光並顯示文字後「再以『咻』的過場進入房間畫面」，`spec.md:61` 規定「過場結束」後才進入房間畫面；`ui/plan.md:94` 寫約 1.6 秒後「咻」地退場「並進入房間」；雛形 `ui/index.html:116` 的 `.fx-pair` 以 `rgb(3 5 12 / 0.72)` 蓋住下方畫面；`research.md:23` 讓房間在特效層下方先就緒，沒有規定房間要露出。程式 `frontend/src/App.jsx:613-614` 先存入房間再播放，`frontend/src/EntranceEffects.css:9-14` 的 `.match-splash` 沒有底色，閃光與文字期間已看得到房間畫面 | 為 `.match-splash` 加上蓋住房間的深色底（同雛形 `rgb(3 5 12 / 0.72)`），隨文字「咻」地退場時淡出，再露出房間；房間仍在特效層下方先就緒（`research.md` §2），FR-008 與 NFR-002 不受影響；改完後請使用者再看一次畫面 | 附加任務 |
| G23 | 矛盾 | MEDIUM | FR-004；`ui/plan.md` §5「暱稱空白」；`spec.md` Assumptions「現有的線上配對與開局」；code review | `ui/plan.md:111` 的觸發條件是「沒有輸入任何文字」；雛形 `ui/index.html:377` 先 `.trim()` 再判斷，只有空白的暱稱也被擋下；`spec.md:146` 規定沿用現有的暱稱規則，001 的後端 `backend/src/pvp1a2b_backend/domain/rules.py:11-15` 只檢查長度，接受只有空白的暱稱。程式 `frontend/src/App.jsx:44-46` 只在完全沒有輸入時顯示「請輸入暱稱」 | 程式照 `ui/plan.md` §5 的文字與 `spec.md` 的沿用規則。由 `ui-plan` 拿掉雛形的 `.trim()`，或在 §5 寫明只有空白的暱稱如何處理；若要拒絕只有空白的暱稱，屬於改變 001 FR-014 的暱稱規則，要先以 `s-specify` 修改需求 | 上游缺口：`ui-plan` |
| G24 | 矛盾 | LOW | FR-007；`ui/plan.md` §4「雙方已準備」；`spec.md` Out of Scope「其他畫面的改版」 | `ui/plan.md:97` 寫對手顯示「等待房主開始遊戲」；`spec.md:141` 規定準備畫面只更換頁首標題；程式 `frontend/src/App.jsx:208` 沿用既有的「等待房主開始」 | 程式照 `spec.md`。由 `ui-plan` 把 §4「雙方已準備」的文字改為「等待房主開始」 | 上游缺口：`ui-plan` |

### 下一步

1. 依 G23、G24 執行 `ui-plan`。
2. 執行 `tasks` 附加模式，把 G22 附加為新的 Convergence Phase。
3. 執行 `implement`，只跑新的 Phase。
4. 執行第 5 輪 `converge`。

## 第 5 輪

- **日期**：2026-12-12
- **評估狀態**：程式是 commit `4d632e8`（Phase 8 的 T061～T062 已 commit）；`ui/plan.md`、`ui/index.html` 有未 commit 的變更（第 4 輪 G23、G24 的處理結果），`convergence.md` 尚未 commit
- **結果**：已收斂（附加任務 0、上游缺口 0、不處理 0）

### 檢查範圍

| 項目 | 數量 | 說明 |
|---|---|---|
| 功能需求 | 10 | FR-001～FR-010 |
| 非功能需求 | 4 | NFR-001～NFR-004 |
| 成功標準 | 4 | SC-001～SC-004，沒有排除上線後指標 |
| User Story 情境 | 13 | US1 4、US2 5、US3 4 |
| Edge Case | 7 | `spec.md` Edge Cases 的 7 項 |
| 系統介面 | 4 | 和第 1 輪相同 |
| 技術決定 | 4 | `research.md` §1～§4，和第 1 輪相同 |
| 憲法規則 | 0 | `.agents/constitution/` 不存在，`shared.md` 與 `skills/implement/code.md` 都略過 |
| 任務 | 62 | T001～T062 全部已勾選；勾選不算證據，T061、T062 對照程式，其餘任務對照 Phase 8 修改後的程式 |
| 待確認 | 3 | 待確認 1～3 都已有上游決定，程式已照做 |
| 前一輪缺口 | 3 | G22～G24 重新確認後都已沒有缺口 |

程式範圍：和第 3 輪相同。搜尋關鍵字 `intro-effect`（F1）、`code-digit`（F1）、`match-splash`（F2）、`screen-flash`（F2、F3）、`start-gate`（F3）找到的檔案都已在程式範圍內，沒有新增檔案。

前一輪缺口的重新確認：

- G22：`frontend/src/EntranceEffects.css:9-16` 的 `.match-splash` 加上深色底 `rgb(3 5 12 / 0.72)`，和雛形 `ui/index.html:116` 的 `.fx-pair` 相同；`:47-48` 與 `:68-72` 的 `splash-veil` 在 1.2 秒起和文字一起淡出，只改變 `opacity`，符合 `research.md:46`；閃光與文字期間房間被蓋住，退場後才露出，符合 `spec.md:61`、`:68` 與 `ui/plan.md:94`；使用者已在 T062 確認外觀。
- G23：雛形 `ui/index.html:378` 已拿掉 `.trim()`，只在暱稱欄完全沒有文字時擋下，和 `ui/plan.md:111` 的「沒有輸入任何文字」、`spec.md:146` 的沿用暱稱規則及程式 `frontend/src/App.jsx:44-46` 一致。
- G24：`ui/plan.md:97` 已改為對手顯示「等待房主開始」，和 `spec.md:141` 及程式 `frontend/src/App.jsx:208` 一致。

### 缺口

| ID | 缺口類型 | 嚴重度 | 來源 | 證據 | 剩餘工作 | 處理 |
|---|---|---|---|---|---|---|

### 下一步

1. 已收斂，不需要再執行 `converge`。
2. 本輪沒有「附加任務」，不執行 `tasks` 附加模式。
