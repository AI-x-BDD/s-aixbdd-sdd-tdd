# 四子棋 MVP：Workflow 提示詞手冊 v1

這份手冊列出從無到有做出四子棋 MVP 時，每一步要輸入的提示詞。照順序複製貼上，就能跑完本專案的 AI x TDD Workflow。

- **目標**：Vue 前端加 Spring Boot 後端。兩種對戰模式：玩家對機器人、玩家 A 對玩家 B。
- **需求來源**：`docs/四子棋/需求與設計資料.md`（整理自 Notion）、`docs/四子棋/對局示意圖.png`。
- **UI 的做法**：不新增 Skill。設計資料用提示詞交給 `/system-analysis`，由它委派既有的 `ui-plan` 產出畫面規劃與 HTML 雛形。
- **spec 目錄**：`/s-specify` 會自動決定編號，預期是 `specs/005-connect-four/`。如果實際名稱不同，把下面所有 `specs/005-connect-four` 換掉。

---

## 總覽

```mermaid
flowchart TD
    P["準備：決定範圍、確認環境"] --> S0["Step 0 /constitution"]
    S0 --> S1["Step 1 /s-specify"]
    S1 --> R1{"spec 審查通過？"}
    R1 -- 否 --> S1b["Step 1b 修 spec 或 /clarify-over-specs"] --> R1
    R1 -- 是 --> S2["Step 2 /technical-research"]
    S2 --> R2{"技術決策 OK？"}
    R2 -- 否 --> S2b["追問或改決策"] --> R2
    R2 -- 是 --> S3["Step 3 /system-analysis<br/>（餵 UI 設計）"]
    S3 --> R3{"API、畫面雛形 OK？"}
    R3 -- 否 --> S3b["Step 3b 改雛形或合約"] --> R3
    R3 -- 是 --> S4["Step 4 /testplan"]
    S4 --> R4{"你確認 testplan？"}
    R4 -- 否 --> S4
    R4 -- 是 --> S5["Step 5 /tasks → commit 規格"]
    S5 --> S5a["Step 5a /analyze"]
    S5a --> R5{"有 CRITICAL？"}
    R5 -- 有 --> S5b["修上游文件"] --> S5a
    R5 -- 沒有 --> S6["Step 6 /implement<br/>逐 Phase：初始化 → 各 User Story → Polish"]
    S6 --> S7["Step 7 人工 QA"]
    S7 --> S8["Step 8 覆蓋率迴圈"]
    S8 --> S9["Step 9 /converge 迴圈"]
    S9 --> S10["Step 10 /code-review 迴圈"]
    S10 --> S11["Step 11 README、測試結果、commit、push"]
```

| 步驟 | 指令 | 會不會停下來問你 | 迴圈結束條件 |
| --- | --- | --- | --- |
| 準備 | —— | —— | 「準備」表格的事都決定了 |
| 0 | `/constitution` | 規則不清楚時 | —— |
| 1 | `/s-specify` | 需求有大缺口時 | spec 審查清單全部通過 |
| 2 | `/technical-research` | 技術限制衝突時 | 你接受全部技術決策 |
| 3 | `/system-analysis` | 問視覺風格（已在提示詞給齊，應該不會問） | 雛形和示意圖一致、API 合理 |
| 4 | `/testplan` | **一定會，等你確認** | 你回覆「確認」 |
| 5 | `/tasks` | 重跑時問要不要覆寫 | —— |
| 5a | `/analyze` | 不會 | 沒有 CRITICAL |
| 6 | `/implement` | 不會 | 每個 Phase 的 Checkpoint 通過 |
| 7 | 人工 QA | —— | 兩種模式都玩完一局 |
| 8 | 覆蓋率 | —— | 重要規則都有測試保護 |
| 9 | `/converge` | 不會 | 結果是「已收斂」 |
| 10 | `/code-review` | 不會 | 沒有必須修的問題 |
| 11 | 文件、commit | —— | 兩個 remote 都推送 |

---

## 準備：開始前要決定的事

這幾件事會寫進 Step 1～3 的提示詞。下面的提示詞先填了**建議值**，不同意就直接改提示詞。

| 要決定的事 | 建議值 | 理由 |
| --- | --- | --- |
| 雙人模式是同機輪流，還是線上對戰 | 同一個瀏覽器輪流下 | Notion 把真人同步放在後續版本；線上對戰要加配對、同步、斷線，範圍大很多 |
| 對局狀態要不要存資料庫 | 首版放在後端記憶體，不用資料庫 | MVP 只要能玩完一局；少一個資料庫，環境設定和測試都簡單 |
| 程式放哪裡 | `connect-four/backend`、`connect-four/frontend` | 不動到既有的 1A2B（`backend/`、`frontend/`） |
| 首版要不要做落子動畫 | 做簡單的垂直落下，不做其他特效 | Notion 第 01 節說「動畫是下一步的設計目標」，第 03 節又說「Vue 顯示落點預覽與動畫」，兩處矛盾；簡單落下的手感是 Notion 想保留的重點 |
| 要不要「玩法」按鈕 | 首版不做，只留一句「選一欄落子，連成四顆就贏」 | Notion 第 04 節標為「待選」，示意圖也沒有這個按鈕 |
| 前端要不要單元測試 | 不做，前端只用 Playwright E2E；覆蓋率只量後端 | 規則與機器人都在後端；前端邏輯少，E2E 已能涵蓋 |

已確認的環境（2026-12-12）：本機有 Java（OpenJDK 25）、Maven 3.9、Node 26、npm 11、Docker、uv；沒有 Gradle。1A2B 用了 8000、5173、3307、8010、5180 這些連接埠。

---

## Step 0：建立專案憲法

**目的**：讓之後每個 Skill 的文件都用繁體中文。`/s-specify` 一開始就會讀憲法，所以這一步要在 Step 1 之前。

```
/constitution 這個專案所有 SDD 文件的說明文字一律使用臺灣繁體中文；識別字、路徑、指令、套件名稱與業界通用的技術術語保留原文。產品畫面文字的語言依 spec 的需求。
```

再寫一條程式規範。`/implement`、`/converge` 會讀 `.agents/constitution/skills/implement/code.md`，`/code-review` 審查時也需要規範依據：

```
/constitution 這個專案的程式規範：Java 依 Spring Boot 慣例分層（controller、service、domain），棋盤規則與機器人放在不依賴 Spring 的 domain 類別；Vue 用 Composition API 與 <script setup>；測試名稱以 testplan.md 的案例編號開頭；程式碼註解使用繁體中文。規則請寫在 implement 的 code.md。
```

**檢查**：`.agents/constitution/shared.md` 與 `.agents/constitution/skills/implement/code.md` 出現這些規則，內容和你說的一致。

---

## Step 1：寫需求規格

```
/s-specify 我要做一個四子棋（Connect Four）網頁遊戲的最小可行版本，功能簡稱請用 connect-four。請先讀 docs/四子棋/需求與設計資料.md 與 docs/四子棋/對局示意圖.png，依這兩份資料寫規格。

範圍：
1. 兩種對戰模式，開始前讓玩家選：
   - 與機器人對戰：玩家先手，機器人依資料第 3 節的規則回一手。
   - 雙人對戰：玩家 A 與玩家 B 在同一個瀏覽器輪流下，A 先手。
2. 規則依資料第 2 節：7 欄 × 6 列；棋子落到該欄最下方的空格；滿欄不能下，棋盤和回合不變；橫、直、斜連四獲勝；棋盤下滿且沒有人連四是和局；最後一手同時下滿又連四時判勝。
3. 機器人：自己能贏就下；對方下一手能贏就堵；否則依第 4、3、5、2、6、1、7 欄的順序選有空位的欄。對方有兩個以上的勝點時，也依這個順序挑一個堵。
4. 對局結束顯示結果（誰獲勝或和局），可以按「再玩一局」回到空盤，先手不變；對局中可以按「重新開始」。
5. 驗收走法：機器人模式從空盤開始，玩家／機器人交替投 4、4、6、4、5、3、7，玩家在底列連四獲勝。

首版不做：線上對戰、帳號登入、會員、多難度、邀請朋友、「玩法」說明按鈕、對局紀錄保存（關掉頁面後不保留對局）。
畫面需求請寫成使用者看得到的行為，例如「選到某一欄時顯示落點預覽」「按下後棋子垂直落到落點」；顏色與版面細節留給後面的畫面規劃。
需求不清楚的地方請用 clarify 問我。
```

**AI 可能會問**：先手可不可以換、「再玩一局」後誰先手、和局怎麼顯示、雙人模式顯示什麼名稱。依你的想法回答；不想決定就說「你照業界常見做法決定」。

### Step 1 的審查清單（迴圈：不通過就修，再看一次）

- [ ] 有兩種模式各自的 User Story，以及「選模式」「再玩一局」「重新開始」。
- [ ] 規則 2～4 每一條都有 Acceptance Scenario（Given／When／Then）。
- [ ] 機器人三個優先順序、雙重威脅只能堵一個，都有 Scenario。
- [ ] 驗收走法 4、4、6、4、5、3、7 寫在某個 Independent Test 或 Scenario。
- [ ] Out of Scope 列出首版不做的項目。
- [ ] `checklists/requirements.md` 沒有未通過的項目。

**修 spec 的提示詞**：

```
請修改 specs/005-connect-four/spec.md：<寫出要改的地方>。改完重新檢查 checklists/requirements.md。
```

**想多問幾題時（選用）**：

```
/clarify-over-specs specs/005-connect-four 請問 5 題，優先問：機器人堵哪一邊、和局判斷、再玩一局的先手、雙人模式的顯示、滿欄時的提示。
```

---

## Step 2：技術選型

```
/technical-research specs/005-connect-four
技術限制：
- 前端：Vue 3 + Vite。要不要 TypeScript、Pinia、Vue Router 請你依需求決定並寫出理由。
- 後端：Java + Spring Boot，版本要能在本機的 OpenJDK 25 上執行；建置工具用 Maven（本機沒有 Gradle）。
- 對局狀態：首版放在後端記憶體，不用資料庫。
- 前後端分工：Spring Boot 決定合法落點、回合、機器人的選擇與勝負；Vue 只負責顯示、落點預覽與落子動畫。
- 測試：
  - 後端：棋盤規則與機器人用 JUnit 5 直接測 Java 類別；API 用 Spring Boot Test 打真的 HTTP 端點。
  - 前端：只用 Playwright E2E（Chromium），從瀏覽器操作，經過 Vite 打到真的 Spring Boot；首版不做前端單元測試。Setup 要安裝瀏覽器（npx playwright install chromium），並確認 npx playwright test 能執行。
  - 覆蓋率：只量後端，用 JaCoCo 產生報告。
  - 請在 research.md 的測試決策寫出兩端的測試命令與後端的覆蓋率命令，並列進 techstack.md 的品質與測試。
- 目錄：connect-four/backend、connect-four/frontend。不要動到既有的 backend/、frontend/（那是 1A2B）。
- 前後端連線：開發時用 Vite proxy 把 /api 轉給 Spring Boot，不用 CORS。
- 連接埠：不要用 8000、5173、3307、8010、5180（1A2B 已使用）；請選定前端、後端、E2E 用的埠，寫進 research.md。
```

**檢查**（迴圈：看不懂或不同意就問，直到接受全部決策）：

- [ ] 每個決策都有依據與被捨棄的方案。
- [ ] Spring Boot 版本與 Java 25 相容的依據寫清楚了。
- [ ] 前後端怎麼溝通寫清楚了（例如 REST，一次落子一個請求）。
- [ ] 兩端的測試命令、後端覆蓋率命令、連接埠、Vite proxy 都寫在 `research.md`。

```
請解釋決策 <N>：<看不懂的地方>。
```

要改決策時（重跑會問要不要覆寫，所以先寫「同意覆寫」）：

```
/technical-research specs/005-connect-four 同意覆寫。其他決策不變，決策 <N> 請改成 <你的選擇>，理由是 <理由>。
```

---

## Step 3：系統分析與畫面規劃

**UI 的做法**：把 Notion 的設計直接寫進提示詞。`ui-plan` 要拿到氣質、配色、字體三項才不會再問你。

```
/system-analysis specs/005-connect-four
畫面請依 docs/四子棋/對局示意圖.png 與 docs/四子棋/需求與設計資料.md 第 5 節規劃，雛形要和示意圖的版面一致：
- 氣質：安靜、專注的桌遊風，盤面佔最大的視覺空間，一眼看出輪到誰下。
- 配色：米白底；霧面深綠棋盤；玩家（或玩家 A）用珊瑚橘棋子；機器人（或玩家 B）用奶油色棋子。不要海洋主題。
- 字體：標題用粗體襯線字（像示意圖的「四子棋」），內文用無襯線字；只用本機字型堆疊，不引用線上字型。
- 版面：頁首左邊是 logo 與「CONNECT FOUR」，右邊是模式標籤（例如「訪客對局」）；左邊是標題、說明與棋盤（欄號 1～7、棋盤下方「點選任一欄落子」與「7 欄 × 6 列」）；右邊是對局狀態、兩張玩家卡（目前輪到的人反白，附「第 N 手」）、落點預覽說明、「重新開始」按鈕。
- 互動：滑到或選到某一欄時，該欄反白，上方顯示待落的棋子，虛線圈預告落點；按下才垂直落下（簡單的落下動畫即可）。對局結束顯示結果與「再玩一局」。
- 雙人模式：沿用同一個版面，玩家卡改成「玩家 A」「玩家 B」，標題區改成「雙人對局」。
- 選模式的畫面：進入時讓玩家選「與機器人對戰」或「雙人對戰」，風格和對局畫面一致。
- 玩法提示：棋盤旁只留一句「選一欄落子，連成四顆就贏」，首版不做「玩法」按鈕。
- 資料：對局狀態只存在後端記憶體。plan.md 不要列資料庫介面，也不要產生 data/data-model.dbml。
```

**檢查**（迴圈：不一致就改，直到雛形和示意圖一致）：

- [ ] 用瀏覽器打開 `specs/005-connect-four/ui/index.html`，和示意圖並排比對：配色、版面、欄號、玩家卡、按鈕。
- [ ] 雛形能點：選欄有落點預覽、能切換兩種模式、有結束畫面。
- [ ] `contracts/openapi.yaml`：有建立對局（帶模式）、落子、查詢對局的 API；落子的回應有新棋盤、落點、輪到誰、結果；機器人模式的回應有機器人的那一手。
- [ ] `plan.md` 的系統介面盤點：沒有資料庫介面（首版用記憶體）。

**改雛形**：

```
/ui-plan specs/005-connect-four 同意覆寫。沿用 ui/plan.md 的氣質、配色與字體。請修改雛形：<例如棋盤顏色太亮，改成更暗的霧面深綠；玩家卡的「第 N 手」標籤改到右上角>。
```

**改 API**：

```
/api-plan specs/005-connect-four 同意覆寫。請修改合約：<例如落子回應要包含機器人那一手的欄位與落點>。
```

---

## Step 4：測試計畫

```
/testplan specs/005-connect-four
```

**Skill 會停下來等你確認。** 先照下面的清單審查（迴圈：不通過就請它改，再審一次）：

- [ ] 每個 User Story 恰好一條 Acceptance Journey；機器人模式的 Journey 就是驗收走法 4、4、6、4、5、3、7。
- [ ] 規則各有 TDD Slice：空盤落到最底格、同欄第二顆疊在上方、滿欄不能下且回合不變、橫連四、直連四、兩種方向的斜連四、和局、最後一手下滿又連四判勝。
- [ ] 機器人各有 TDD Slice：自己能贏就下、對方能贏就堵、中間優先順序、雙重威脅依順序堵一邊。
- [ ] 規則與機器人的 Slice 測的是 Java 類別（Notion：「由 Java 單獨測」），API 與畫面另有自己的 Slice。
- [ ] 每個案例有具體輸入（棋盤狀態或落子順序）與可以直接當斷言的預期輸出。
- [ ] 測試命令和 Step 2 的 `research.md` 一致。

**要修改時**：在同一個對話直接回覆修改內容。Skill 會修正後重跑查核腳本，再請你確認。

```
請修改：<例如補一個「右上到左下」方向的斜連四 Slice；機器人的 Journey 改用驗收走法>。
```

如果已經換了新對話（Skill 不在等你確認），改用：

```
/testplan specs/005-connect-four 同意覆寫。請修改：<要改的地方>。
```

**確認時**：

```
確認 testplan.md。
```

---

## Step 5：拆任務，並 commit 規格文件

```
/tasks specs/005-connect-four
```

**檢查**：

- [ ] Phase 1 Setup 有建立 `connect-four/backend`（Spring Boot、Maven）與 `connect-four/frontend`（Vue、Vite、Playwright）的任務，這就是**專案初始化**。
- [ ] 每個 TDD Slice 與 Journey 都拆成紅燈、綠燈、重構三個任務。
- [ ] Journey 與後面的 Slice 沒有重複驗證前面任務已完成的行為（否則紅燈會第一次就通過，不能打勾）。

規格文件不會自動 commit。實作前先手動 commit：

```
commit specs/005-connect-four/ 與 .agents/constitution/ 的規格文件，以及 docs/四子棋/ 的需求資料、示意圖、本手冊、goal-規則.md、goal-模式方案.md、goal-討論-codex.md、goal-進度.md、自動決策紀錄.md。逐檔列出要提交的檔案，不要整個目錄加入。然後推送到 origin 與 wsa。
```

---

## Step 5a：實作前的一致性檢查（迴圈）

```
/analyze specs/005-connect-four
```

- 有 CRITICAL 時：依 `analysis.md` 每個問題的「處理 Skill」修正，再重跑 `/analyze`，直到沒有 CRITICAL。
- 沒有 CRITICAL 後，commit 修正，並記下這時的 commit 編號，當作 Step 10 審查的起點（`review_base`）。`/implement` 每完成一個任務都會 commit `tasks.md`，之後就找不回這個點了：

```
git rev-parse HEAD
```
- 修正提示詞範例：

```
依 specs/005-connect-four/analysis.md 的 <問題編號>，用 <處理 Skill> 修正：<問題摘要>。
```

---

## Step 6：依任務實作（含專案初始化）

建議一次跑一個 Phase，每個 Phase 結束後看一下結果再往下。`/implement` 有同名的全域版，提示詞要寫專案版路徑。

**6-1 專案初始化（Setup）**：

```
/implement specs/005-connect-four/tasks.md 範圍是 phase:1。依專案的 .agents/skills/implement/SKILL.md 執行（不要用家目錄的通用版）。
```

檢查：`connect-four/backend` 能 `mvn test`；`connect-four/frontend` 能 `npm run build` 與 `npx playwright test`；`git status` 沒有出現 `node_modules/`、`target/`、`dist/`、`test-results/`（要已加進 `.gitignore`）。

**6-2 之後的 Phase**（把 `<N>` 換成 2、3、4……，Phase 編號看 `tasks.md` 的 `## Phase N:`）：

```
/implement specs/005-connect-four/tasks.md 範圍是 phase:<N>。依專案的 .agents/skills/implement/SKILL.md 執行。
```

**想一次跑完時**：

```
/implement specs/005-connect-four/tasks.md 做到全部任務完成。依專案的 .agents/skills/implement/SKILL.md 執行。
```

**每個 Phase 後檢查**：

- [ ] 完成報告的 Checkpoint 通過；看「決策紀錄」有沒有你不同意的決定。
- [ ] `git log --oneline`：紅燈 `test`、綠燈 `feat`、重構 `refactor` 分開。
- [ ] 有任務受阻時：看完成報告的原因，修好上游文件或環境後，用同一個提示詞重跑（重跑會重新嘗試受阻的任務）。

---

## Step 7：人工 QA

照完成報告的「本機啟動方式」啟動前後端，然後：

1. 機器人模式：玩家依序點第 4、6、5、7 欄（另外三手是機器人下的）。機器人應該依序回第 4、4、3 欄，玩家在底列 4～7 連四獲勝，之後機器人不再落子。
2. 機器人模式：自己亂下，試試機器人會不會堵你、會不會自己贏。
3. 雙人模式：A、B 交替點第 1、2、1、2、1、2、1 欄，A 在第 1 欄直連四獲勝；再玩一次試試和局（或盡量填滿）。
4. 每種模式都試「滿欄」「重新開始」「再玩一局」。
5. 和示意圖比對畫面。

**發現問題時**：

```
我在 QA 時發現：<步驟>，預期 <結果>，實際 <結果>。<附截圖>
請先判斷這是規格沒寫、測試沒涵蓋，還是實作錯誤。是實作錯誤時，先寫一個會失敗的測試，再修正。需要改規格或測試計畫時，先告訴我要改哪裡，我同意後再改。
```

---

## Step 8：覆蓋率迴圈（Workflow 原本沒有這一步）

**目的**：找出重要規則還沒有測試保護的地方，用 TDD 補上。目標不是把數字衝高，而是確認規則、機器人、API 的分支都有測試。

**8-1 量覆蓋率**：

```
請在 connect-four/backend 執行 research.md 記錄的覆蓋率命令，列出覆蓋率報告中沒被測到的規則、機器人與 API 分支（類別、方法、行號），並說明每個分支對應 spec 的哪一條需求。可以產生建置與報告檔，不要修改原始碼與測試。
```

**8-2 補既有案例的測試資料**：未覆蓋的分支屬於既有案例的行為時，指定測試檔與案例，在既有測試中加入新的輸入資料，不新增案例。行為已經存在，所以測試第一次就會通過：記錄「第一次就通過」，不製造假紅燈，也不在 tasks.md 打勾紅燈任務。

```
請為 8-1 列出的分支 <分支>，直接在 <測試檔> 的既有案例 <案例編號> 補上輸入資料並執行，不要啟動 tdd 的選案流程，記錄實際結果。測試失敗時，依 docs/四子棋/goal-規則.md 第 4 節先寫出失敗原因再修正實作，修好後重新驗證。完成後跑兩端完整測試並 commit（test）。
```

**8-3 需要新案例時，不要自己加**：`check_testplan.py` 與 `check_tasks.py` 都要求編號依文件順序連號，新案例或新任務插進原本的 User Story 會讓編號不連號，查核失敗。所以分支無法歸到既有案例時，把它記進 `自動決策紀錄.md` 的「待決」，留給使用者決定（例如下一版重新跑 `/testplan`），不要自己新增案例或任務。缺少的是「行為」（不只是測試）時，交給 Step 9 的 `/converge` 處理。

**迴圈結束條件**：8-1 列出的每個分支都已處理成下列其中一種：已補在既有案例、在自動決策紀錄寫明不補的理由（例如 getter、設定類別）、列為「待決」、或是行為缺口移交 Step 9。移交的行為缺口仍要在 Step 9 解決。

---

## Step 9：收斂檢查迴圈

```
/converge specs/005-connect-four
```

- 結果是「已收斂」：進入 Step 10。
- 有「附加任務」：

```
/tasks specs/005-connect-four 附加模式，依 convergence.md 最新一輪加入 Convergence Phase。
```

```
/implement specs/005-connect-four/tasks.md 範圍是 phase:<Convergence Phase 的編號>。依專案的 .agents/skills/implement/SKILL.md 執行。
```

- 有「上游缺口」：依 `convergence.md` 處理欄指名的 Skill 修正文件，例如：

```
依 specs/005-connect-four/convergence.md 的 <缺口編號>，用 <處理 Skill> 修正：<缺口摘要>。
```

修完再跑一次 `/converge`，直到「已收斂」。

---

## Step 10：程式碼審查迴圈

`/code-review` 有同名的全域版，提示詞要寫專案版路徑。先找出 Step 5 規格 commit 的編號，代入下面的提示詞：

```
cat docs/四子棋/goal-進度.md   # 找 Step 5a 記下的 review_base
```

沒有記下時，找 Step 6 第一個任務（Setup）commit 的父 commit，並確認 `git diff --stat <它>...HEAD` 包含 Setup 建立的檔案。

```
/code-review 依專案的 .agents/skills/code-review/SKILL.md，審查從 <review_base> 到現在的變更，對照 specs/005-connect-four/spec.md。
```

**處理審查結果**：

```
請修正 code-review 的 <問題編號>。只整理程式、不改行為的，在測試全部通過的保護下重構並 commit（refactor）；要改行為的，先寫會失敗的測試再修正。
```

每一輪審查前，先 commit 所有待審的程式與測試。修改程式後，重跑 `/converge`、兩端完整測試、覆蓋率與受影響的 E2E，並更新截圖。修完再審一次，直到沒有必須修的問題。

---

## Step 11：文件、測試結果與繳交

```
請在 connect-four/README.md 寫出：專案簡介、兩種模式怎麼玩、本機啟動方式、兩端的測試命令與後端的覆蓋率命令。然後執行兩端的完整測試與後端覆蓋率，把通過數、失敗數與後端覆蓋率寫進 connect-four/README.md 的「測試結果」一節，附執行日期。
```

```
更新根目錄 README.md 的「道館 4 各題的作品」：第二題的作品是 connect-four/，寫出 spec 目錄、testplan.md、tasks.md 的路徑與執行方式。然後 commit，推送到 origin 與 wsa。
```

---

## 附錄 A：每一步都可以用的通用提示詞

| 情況 | 提示詞 |
| --- | --- |
| Skill 列出多份 spec 後停止 | 在原提示詞加上 `specs/005-connect-four` 重跑 |
| 問要不要覆寫 | `同意覆寫` 或 `不要覆寫，沿用既有檔案` |
| 看不懂產出 | `請用白話解釋 <檔案> 的 <段落>，舉一個四子棋的例子。` |
| 想重寫 spec | 重跑 `/s-specify` 會建立新的 `specs/006-…`，不會覆寫 005。要改 005 時用 Step 1 的「修 spec」提示詞 |
| 不確定下一步 | `依 docs/四子棋/workflow-提示詞-v1.md，我目前完成 Step <N>，下一步要做什麼？` |

## 附錄 B：這份手冊的確定程度

- **已查證**：各 Skill 的輸入、會停下來的地方、`/implement` 範圍寫法（`phase:N`）、`/tasks` 附加模式的關鍵字、`/testplan` 重跑會整份覆寫、`/tdd` 沒有指定步驟時會挑還沒有測試的案例、全域同名 Skill（implement、tdd、code-review）、本機工具與 1A2B 的連接埠。
- **推論，還沒實際跑過**：Step 8 的覆蓋率迴圈。Workflow 原本沒有這一步，目前只做「補既有案例的測試資料」；需要新案例時列為待決（2026-12-12 依 Codex 兩輪審查修訂）。
- **Workflow 的限制（可以當第三題的題材）**：`/testplan` 沒有「只新增案例」的模式，重跑會整份重寫；`/tasks` 的附加模式只吃 `convergence.md`，不吃新增的測試案例；`tdd` 直接執行時不會 commit。
- **要你決定**：「準備」一節表格中的事。
