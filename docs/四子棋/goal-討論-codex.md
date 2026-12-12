# 四子棋 MVP 的 /goal 審查意見（Codex 執行版）

2026-12-12｜審查 [模式方案](goal-模式方案.md)、[執行規則](goal-規則.md)、[Workflow v1](workflow-提示詞-v1.md) 與 [需求與設計資料](需求與設計資料.md)。

**建議保留四個 goal，把第一次交接移到 Step 4。** Codex 能自動續跑。使用者看過測試計畫後，在啟動 Goal 2 時一併確認版本，接著才拆任務及實作。兩個工具共用完成條件、決策紀錄與進度檔，各自處理啟動參數和停止狀態。

若希望連測試計畫都由 AI 決定，請使用者在啟動前明確授權第 4 節的代理自查。這會改變原 Skill 的確認程序。建議第一次保留人工確認。

## 1. Codex 會不會自己繼續？

**會，有條件。** 本機 `codex-cli 0.177.3` 的 `codex features list` 顯示 `goals stable true`。依 [OpenAI Goals 指南](https://developers.openai.com/cookbook/examples/codex/using_goals_in_codex)，回合結束時 Codex 可依證據判斷是否完成。目標仍為 active、預算足夠、對話閒置、沒有排隊的輸入或待處理工作時，系統可自動開下一輪。只做規劃的回合不觸發續跑。自動續跑的一輪若沒有呼叫工具，系統會抑制下一次續跑。

建議修改模式方案 §2、§5 與執行規則 §6。

- 移除共用規則中「另一個模型只看對話」的假設。Codex 可讀檔、跑命令、驗證結果。官方沒有保證每輪另派評估模型。Goal 1 要明寫「實際建立並查核文件」，避免只提出計畫。
- [CLI 指令](https://learn.chatgpt.com/docs/developer-commands?surface=cli) 的目標上限為 4,000 字元。用 `/goal` 查看，`/goal edit` 修改，`/goal pause`、`/goal resume`、`/goal clear` 控制。目標綁定當前對話。換新對話要重新指定下一段，四段不會自行串接。
- **40／80／60／15 輪只能當提示，沒有硬性輪數上限的保證。** 本次可見的建立介面有 `token_budget`，沒有回合上限。需要限制用量時，明確指定 token 預算並核對建立結果。別把輪數換算成 token。建議改記各步驟的修復次數與無進展原因。預算用完也不能算通過。
- 本次 Codex 的目標工具要求同一阻礙連續出現至少三個 goal 回合，且需要外部變更或使用者輸入才能再推進，才可標為 `blocked`。這包含起始回合。一次回合內修三次仍只算一回合。使用者明確要求暫停才標為 `paused`。這些狀態規則限本次介面，未實跑驗證。

建議把下段放在共用規則，四個 goal 分別指定第 5 節的一列。

> 讀取執行規則、Workflow、本段完成條件及已有進度。先核對工作目錄和上次證據。實際執行本段第一個未通過項目，驗證後接著做下一項。每個 Step 結束時更新進度。仍有可做的工作就繼續，不等待「繼續」指令。遇阻先做不依賴它的項目。無法再推進時列出失敗證據、已試做法及解除條件。所有必要條件均有證據才宣告本段完成。不得跨段、推送或把受阻當成功。

## 2. 無人看管的權限與環境

本次工作階段是 `approval_policy=never`、`sandbox_mode=danger-full-access`，網路已開。這能免去命令核准提示，仍須遵守使用者授權、主機權限、Git hooks 和專案規則。新對話啟動時重新核對權限。

| 執行環境 | 建議 |
| --- | --- |
| 一般開發機 | 優先使用受限權限設定。可從 `codex -a never -s workspace-write -c sandbox_workspace_write.network_access=true` 試跑環境檢查。`never` 只關閉詢問，被拒絕的命令直接失敗。要另核對憲法、Git、快取與 Docker socket 權限。 |
| 已有外層隔離的專用 VM | 要全程自動寫憲法、commit 和下載，可在 VM 的專案根目錄用 `codex -a never -s danger-full-access`。只帶入必要檔案，不帶私人金鑰或宿主 Docker socket。此設定讓命令可寫整個執行環境。 |

[官方權限文件](https://learn.chatgpt.com/docs/permissions) 說明預設 `:workspace` 保護根目錄的 `.agents` 和 `.git`。只開網路仍可能卡在 Step 0 和 commit。採自訂權限時只開必要寫入位置，保留兩邊 Skills 的保護。參見 [CLI 參數](https://learn.chatgpt.com/docs/developer-commands?surface=cli) 與 [設定參考](https://developers.openai.com/codex/config-reference)。

**本次只讀檢查**。Java 25.0.4、Maven 3.9.11、Node 26.8.2、npm 11.19.1、uv 0.12.1 可執行。`docker info` 取得 Server 29.10.1。對 [Maven Central](https://repo.maven.apache.org/maven2/)、[npm](https://registry.npmjs.org/playwright/latest)、[PyPI](https://pypi.org/simple/) 與[既有 Playwright 版本的 Chromium 壓縮檔](https://cdn.playwright.dev/builds/cft/159.0.8154.6/mac-arm64/chrome-mac-arm64.zip) 發出 HEAD 請求，跟隨轉址後均為 HTTP 200。四子棋尚未選定套件版本。未下載套件、啟動瀏覽器、建立容器或測試 Git 寫入。

**建議改執行規則 §7**。首版用記憶體，只有選定的建置或測試命令依賴容器時才要求 Docker。Setup 要實測 Maven 解依賴、npm 安裝與建置、Chromium 安裝及一個經 Vite proxy 連真後端的煙霧測試。為 Maven、npm、uv、Playwright 指定可寫快取，排除版本追蹤。檢查選定埠可用，避開 8000、5173、3307、8010、5180。只停止本次啟動的服務。

## 3. 專案 Skill 載入

**執行規則 §2 適用。** [Codex Skills 文件](https://learn.chatgpt.com/docs/build-skills) 說明 Codex 會從目前目錄往上找至 repo 根目錄的 `.agents/skills/`。同名項目可同時出現。這次在 `~/.agents/skills/` 找到 `implement`、`tdd`、`code-review` 三個同名目錄。當前可選清單中後兩個各有兩份，`implement` 只列專案版。

建議將 §2 寫成以下三條。

1. 將 Workflow 的斜線名稱視為步驟標籤。從 repo 根目錄讀 `.agents/skills/<名稱>/SKILL.md`，再依 SOP 讀 rules、templates 和 scripts。從指定的 Skill 目錄執行腳本，傳入絕對路徑。進度檔記錄所用路徑。
2. 啟動指令明列允許依流程使用專案版 [s-specify](../../.agents/skills/s-specify/SKILL.md#L3) 和 [clarify](../../.agents/skills/clarify/SKILL.md#L4)。兩者有 `disable-model-invocation: true`。本次 Codex 清單可見兩者，不據此推定各工具的自動觸發行為相同。直接讀檔仍須遵守確認程序。
3. [system-analysis](../../.agents/skills/system-analysis/SKILL.md#L57) 按 Wave 委派 Planner。[code-review](../../.agents/skills/code-review/SKILL.md#L36) 在有 spec 時平行啟動 Standards 與 Spec 子代理。傳給子代理相同的專案路徑、禁止事項與責任範圍。無法委派時記為未完成。

## 4. 代理決策與禁止事項

**可代選已授權的細節。** [clarify](../../.agents/skills/clarify/SKILL.md#L21) 要求等待使用者回答。[testplan](../../.agents/skills/testplan/SKILL.md#L37) 要求使用者明確確認目前版本。[tasks](../../.agents/skills/tasks/SKILL.md#L3) 也以確認過的計畫為前提。建議修改執行規則 §3～5。

- 已定案的六項以 §1 為準。需求資料中較早的「待決定」不重問。可逆細節先排除偏離選項，再採推薦或最小方案。若全部違反需求，記為待決，不選違規選項。沿用原紀錄欄位，加上「依據、決策者、適用版本」。
- 使用者若明確授權，可把指定的訪談或確認改成代理自查。逐項保存證據，註明「代理決定，未經使用者驗證」。三輪仍未通過就停止相依工作。未授權時遵循原 SOP。Step 7 的規格變更、Step 8 新案例與 Step 9 上游修正也要寫明授權範圍。
- 覆寫限本次產生、未經他人修改且尚未被下游引用的同一步驟檔案。先比對差異。實作開始後保留案例編號、任務 ID 與勾選狀態。不得藉覆寫刪除既有內容。
- 同一問題連續修復失敗兩次，主代理先諮詢 Advisor。第三次仍失敗就記錄並轉做獨立工作。保留失敗測試及預期值。依 [implement](../../.agents/skills/implement/SKILL.md#L31) 記錄受阻任務。
- 可遵守不碰 1A2B、舊 specs、兩套 Skills、不刪既有檔、不改歷史、不推送。Step 5、11 只做授權範圍內的本機 commit。根目錄只改 [README 第二題](../../README.md#L14) 指定內容，保留[官方區塊](../../README.md#L55)、VERSION 和 [AGENTS.md](../../AGENTS.md) 規定的結構。進度由外層流程在各 Skill 結束後更新。

## 5. 四個 goal 的完成條件

沿用原方案的產物清單，將 Step 5、5a 移到 Goal 2 開頭。若已授權代理自查，可維持原分段，將下表 Goal 2 的規劃檢查移回 Goal 1。

| Goal | 範圍 | 必須留下的證據 |
| --- | --- | --- |
| 1 規劃 | Step 0～4 | 兩份憲法內容符合 Step 0。spec、需求清單、research、techstack、plan、OpenAPI、UI 計畫與雛形、testplan 齊全。逐項核對 Step 1～4，實際操作雛形並與示意圖比對。測試計畫查核通過，列出版本雜湊、代理決策與待確認項。完成點是交付可審查版本。 |
| 2 實作 | Step 5～6 | 核對已確認版本。tasks 查核通過，analysis 的 CRITICAL 數為 0。修正後重新檢查並提交，保存實作前 SHA。每個 Phase 的 Checkpoint、任務與 commit 可對照。全部任務完成，後端完整測試、前端建置及真實 E2E 通過。 |
| 3 品質 | Step 7 自動部分～10 | 兩模式有斷言及本次終局截圖。JaCoCo 列出規則、機器人、API 未覆蓋分支及處置。最新 convergence 輪次為「已收斂」。兩軸審查無未解的規範硬性違反或 spec 缺漏、超出範圍、實作錯誤。修正後重跑受影響的驗證與兩端全套測試。 |
| 4 文件 | Step 11 | 依新 README 實測啟動、測試、覆蓋率。記錄日期、版本、通過／失敗／略過數及覆蓋率指標。核對根 README 的作品、spec、testplan、tasks 路徑與執行方式。更新進度後提交，核對提交清單與起始狀態的差異。人工 QA 與推送另列待辦。 |

**把「檢查通過」寫成可判斷的條件。** 以下命令從 repo 根目錄執行。前兩項在各文件產出後執行。第三項在實作結束時執行。

```sh
spec_dir="$PWD/specs/005-connect-four"
(cd .agents/skills/testplan && uv run --script scripts/check_testplan.py --spec "$spec_dir/spec.md" --testplan "$spec_dir/testplan.md")
(cd .agents/skills/tasks && uv run --script scripts/check_tasks.py --spec-dir "$spec_dir" "$spec_dir/tasks.md")
(cd .agents/skills/implement && uv run --script scripts/tasks_state.py status "$spec_dir/tasks.md")
```

- 分別檢查退出碼為 0 且 JSON 可解析。[testplan](../../.agents/skills/testplan/scripts/check_testplan.py) 要求 `findings == []`。[tasks](../../.agents/skills/tasks/scripts/check_tasks.py) 要求 `issues == []`、`tasks > 0`，另列 `warnings`。原方案對兩者都查 `findings` 會讀錯欄位。
- [全範圍 status](../../.agents/skills/implement/scripts/tasks_state.py#L378) 要求 `format_issues == []`、`done == total > 0`、`scope.remaining == []`。驗收不加 `--reset`，它會清除受阻紀錄。另看完成報告的 `blocked == 0`。列出受阻原因只能當進度。
- 每步記錄工作目錄、命令、退出碼、關鍵數值、報告路徑、當時 HEAD 與未提交變更。零項測試、必要案例略過、舊截圖均不算通過。對話摘要與 `goal-進度.md` 同步，另記下一步與未解決項。新對話先核對檔案和 Git 狀態。

## 6. 另外四個會影響結果的地方

1. **Step 8 會讓測試計畫與任務脫節。** [check_tasks.py](../../.agents/skills/tasks/scripts/check_tasks.py#L462) 要求每個新增 Slice 在對應 Story 有三個相鄰任務，順序須吻合。優先為既有案例補測試資料。已有正確行為時按 [tdd](../../.agents/skills/tdd/SKILL.md#L32) 記錄首次即通過，不製造假紅燈或空 commit。確需新 Slice 時，先取得對應授權，同步補齊該 Story 的任務並重跑兩個查核。禁止整份重生或只在檔尾追加案例。
2. **Step 10 會漏審實作。** [implement](../../.agents/skills/implement/SKILL.md#L33) 每項任務會提交 tasks.md。事後用 `git log -1 -- specs/005-connect-four` 很可能只找到最後一項。改在 Step 5a 全部通過且提交後，以 `git rev-parse HEAD` 保存 `review_base`。每輪先提交待審修正，核對 `git diff --stat "$review_base"...HEAD` 含前後端，再交給 [code-review](../../.agents/skills/code-review/SKILL.md#L15)。
3. **Step 7 的七手只需玩家點四次。** 依[驗收走法](需求與設計資料.md)，點 4、6、5、7，逐次驗證機器人回 4、4、3，最後玩家底列 4～7 獲勝且不再回手。雙人可交替點 1、2、1、2、1、2、1，驗證 A 直連四。另驗滿欄回合不變、重開、再玩、和局與滿盤勝優先。保留原人工 QA 的畫面與手感檢查。
4. **起始工作區已有未追蹤檔。** 審查前在 main，`docs/四子棋/` 五份輸入均未追蹤。隔離副本要帶入這些檔案。Step 5 逐檔列明可提交範圍，避免整目錄加入。用 `git status --short -uall`、`git diff --cached --name-only` 和 `git ls-files -- connect-four` 核對，排除建置、快取與測試輸出。結束時不得多出未交代的變更。現有數字目錄到 004，[s-specify](../../.agents/skills/s-specify/SKILL.md#L36) 會自行編號。執行前再查，005 已屬本功能就接續，若被別的功能占用則回報衝突。

本次採納 Advisor 的四段交接與隔離執行建議。前者保留測試計畫的確認程序，後者限制全權命令的影響範圍。本次僅查閱文件、腳本、工具介面及環境，未啟動 goal 或執行 Workflow。

## 第二輪確認

**需要修改。** 使用者已授權 AI 代理確認 testplan，Goal 1 可照新版做到 Step 5a，每次代答註明「代理決定，未經使用者驗證」。四段分法可保留。以下問題會卡住執行或讓驗收漏掉變更。

1. **Goal 3 新案例會打亂編號。** [Step 8-3](workflow-提示詞-v1.md#L357) 要把新任務插回原 Story，並從最大 ID 接號。[任務查核](../../.agents/skills/tasks/scripts/check_tasks.py#L579) 要求按文件順序連號，[案例查核](../../.agents/skills/testplan/scripts/check_testplan.py#L268) 對同一前綴也有此要求。我用記憶體範例驗證，將 T003～T005 插在 T001 和 T002 之間，得到「任務 ID 為 T003，預期 T002」。建議在 Step 4 先排齊已知分支。Step 8 優先補既有案例資料。確需獨立新案例時，先在記憶體預檢兩份文件。若無法保留既有 ID、勾選和順序，就列為待決並停下相依工作。不得把三個任務直接移到別的 Phase，[查核也會檢查 Story 與案例順序](../../.agents/skills/tasks/scripts/check_tasks.py#L462)。
2. **Goal 2、3 要區分補測與缺少行為。** [Step 8-2～8-3](workflow-提示詞-v1.md#L351) 改成「既有行為直接指定測試檔與案例補資料，記錄首次結果。缺少行為才排紅燈、綠燈、重構」。[tdd 未指定步驟時](../../.agents/skills/tdd/SKILL.md#L25) 會找尚無測試的案例。[implement 的紅燈驗證](../../.agents/skills/implement/rules/任務驗證-格式規範.md#L13) 要求行為尚不存在且測試失敗。Step 5 拆任務時也要檢查 Journey 和後續 Slice 是否重複驗證已完成的行為。首次就通過時不得把紅燈打勾。
3. **Goal 2 的修復次數與受阻條件要分開。** [規則 §4](goal-規則.md#L39) 的「第三次失敗就改做其他工作」對 [implement](../../.agents/skills/implement/rules/自主決策-格式規範.md#L60) 有例外。建議補上「程式錯誤第三次仍失敗時，記錄問題並改用其他方法修復本任務。只有環境限制、憲法衝突及其相依任務可依 SOP 標為受阻」。[四段提示詞](goal-模式方案.md#L41) 的末句統一引用 §4。Codex 須同一阻礙連續三個 goal 回合、已無可做的工作且需外部介入，才標為 blocked。三次修復不等於三回合。
4. **Goal 3 要界定上游修改權限。** [Step 7](workflow-提示詞-v1.md#L336) 要求改規格或測試計畫前先取得同意，[Step 9](workflow-提示詞-v1.md#L390) 又要求依缺口修正。建議在 [規則 §3](goal-規則.md#L23) 寫明「既定需求內的 testplan 局部修訂沿用代理自查，重跑兩份查核。涉及改變需求、驗收預期或既有 ID 時列為待決」。保留禁止整份覆寫的限制。
5. **Goal 3 要審到最後一次修正。** [Step 10](workflow-提示詞-v1.md#L402) 刪去以第一個 test commit 的前一筆作為備援的說法，這會漏掉先做的 Setup。若遺失 review_base，從歷史核對第一個 Step 6 任務的父提交，確認差異包含 Setup。每輪先提交所有待審的程式和測試，再執行 [code-review 的三點比較](../../.agents/skills/code-review/SKILL.md#L15)。修改程式後重跑收斂、完整測試、JaCoCo 和受影響的 E2E，更新截圖。將 [Step 8-1](workflow-提示詞-v1.md#L348) 的盤點補上 API，並允許產生建置與報告檔，禁止改動原始碼和測試。
6. **Goal 4 的乾淨工作區條件與提交範圍衝突。** [Step 5](workflow-提示詞-v1.md#L265) 只列需求資料、示意圖與手冊。本次 `git status --short -uall` 還列出未追蹤的模式方案、規則和本審查文件。建議 Goal 1 先記錄起始狀態。[Goal 4 條件 3](goal-模式方案.md#L64) 改成「先更新進度，再逐檔提交獲授權的產物。核對起始狀態，沒有本次應提交卻遺漏的變更」。明列進度、決策紀錄、收斂報告與兩張 QA 截圖是否納入提交。保留原有未授權檔案，不為清空狀態而加入或刪除。

本輪只核對文件、腳本與記憶體範例。未啟動 goal，未執行完整 Workflow。

## 第三輪確認

需要修改。

1. [Step 8-2](workflow-提示詞-v1.md#L355) 指定既有案例，卻要求執行完整的 `tdd` 流程。[tdd](../../.agents/skills/tdd/SKILL.md#L25) 未收到指定步驟時會找尚無測試的案例，無法選中要補資料的既有案例。改成「直接在指定測試檔的既有案例補資料並執行，不啟動 tdd 的選案流程。記錄實際結果。若失敗，依規則 §4 修正後再驗證」。
2. [Step 8-3 與迴圈結束條件](workflow-提示詞-v1.md#L358) 要把新案例列為待決，卻只允許已補測或不重要的分支結束迴圈。重要分支若需要新案例，就無法進入 Step 9。改成「每個分支都已補測、記明不補理由、列為待決或移交 Step 9，即可結束 Step 8。移交的行為缺口仍須在 Step 9 解決」。
3. [Goal 3 條件 5](goal-模式方案.md#L58) 和 [Goal 4 條件 1](goal-模式方案.md#L64) 只要求重跑或記錄結果。即使後端回歸測試失敗，也可能符合字面條件。兩處都加上「以最後版本驗證。兩端完整測試及覆蓋率命令均須成功，兩端測試數各大於 0、失敗與錯誤數為 0，必要案例無略過。未通過不得宣告完成」。

## 最終確認

可以執行。
