# 根因報告：testplan－無 plan.md 時無法執行與新案例欄位

- 紀錄目錄：`specs/skill-engineering/02-testplan-無plan時無法執行與新案例欄位/`
- 問題證據：本次對話上下文（使用者依課程第 4 章第 7 單元決定的 9 項客製化需求與「兩條輸入路徑」決定）；目標 spec 目錄 `specs/001-online-pvp-1a2b/` 的檔案清單（只有 `spec.md` 與 `checklists/requirements.md`）；`.agents/skills/testplan/SKILL.md`；`.agents/skills/testplan/rules/測試計劃-格式規範.md`；使用者已定稿的樣板組 `.agents/skills/testplan/templates/testplan.md` 與 `testplan.example.md`（sha256 `606bb232…bdae`）

## 1. 使用者回報的問題

1. 依課程第 7 單元的進度，流程是 spec.md → testplan → tdd。`specs/001-online-pvp-1a2b/` 只有 spec.md，執行 `testplan` 會直接停止。
2. 舊範例引用不存在的 plan.md、contracts/openapi.yaml、ui/plan.md；實際的端點與訊息來自既有程式碼。
3. 使用者已定稿新範例：刪除 Created、Input、Status 與「納入」；案例改為區塊，新增類型（Acceptance Journey／TDD Slice）、意圖、前置條件、具體輸入、觀測通道、預期輸出、必須不變、預期 Red；測試資料改為具名 Fixtures；新增直接測試 Repository 的案例。
4. 使用者決定兩條輸入路徑：有 plan.md 時沿用其介面編號，斷言來源為 contracts/ 與 ui/plan.md；沒有 plan.md 時，從 spec.md（或需求描述）與既有程式碼盤點介面，斷言來源為既有程式碼。

## 2. 驗收條件

| 編號 | 驗收條件 | 來源 | 適用範圍 | 驗收情境 |
| ---- | -------- | ---- | -------- | -------- |
| E1 | 目標 spec 目錄沒有 plan.md、也沒有 techstack.md／research.md，但專案有既有程式碼時，Skill 不停止，產出 testplan.md | 本次 | 通用 | S1 |
| E2 | 有 plan.md 時，「待開發系統介面」的編號、名稱與端點類型和 plan.md「系統介面盤點」相同；沒有 plan.md 時，每個介面列出既有程式碼的檔案路徑，且路徑在專案中存在 | 本次 | 通用 | S1、S2 |
| E3 | 預期輸出中的狀態碼、欄位名稱、錯誤訊息與畫面文字：有 plan.md 時能在 spec.md、contracts/ 或 ui/plan.md 找到相同原文；沒有 plan.md 時能在 spec.md 或「待開發系統介面」列出的程式碼找到相同原文 | 本次 | 通用 | S1、S2 |
| E4 | testplan.md 沒有 `Created`、`Input`、`Status` 行；「測試範疇」只有「不納入」 | 本次 | 通用 | S1、S2 |
| E5 | 每個案例是一個 `### <ID> <名稱>` 區塊，依序有類型、介面／seam、意圖、前置條件、輸入、觀測通道、預期輸出、必須不變、預期 Red、需求依據十個欄位；類型只能是 Acceptance Journey 或 TDD Slice | 本次 | 通用 | S1、S2 |
| E6 | 跨多個畫面或多個步驟的完整使用者流程寫成一個 Acceptance Journey 案例，不拆成以「接續」串起來的多個 TDD Slice；每個 TDD Slice 只驗證一個行為 | 本次 | 通用 | S1 |
| E7 | 「測試資料與環境」有「環境」段與「Fixtures」表；每個案例「前置條件」引用的 Fixture 名稱都出現在 Fixtures 表 | 本次 | 通用 | S1、S2 |
| E8 | 後端案例的「輸入」寫出 request body 或函式參數的具體值；前端案例的「輸入」寫出輸入值與按鈕名稱 | 本次 | 通用 | S1、S2 |
| E9 | 有資料庫介面，且資料存取模組有公開函式時，至少一個案例直接呼叫該函式（介面欄列出資料庫介面編號） | 本次 | 通用 | S1 |
| E10 | 每個 seam 是公開邊界，並寫出所屬介面、能抓到與抓不到的問題 | 既有 | 通用 | S1、S2 |
| E11 | spec.md 的每個 FR、NFR、SC 編號都出現在 testplan.md（需求編號查核沒有「缺少」）；每個 User Story 的 Acceptance Scenario 至少被一個案例引用 | 既有 | 通用 | S1、S2 |
| E12 | 測試組依呼叫依賴排序；ID 為測試組前綴加連續兩位數；「接續」只引用編號更前的案例 | 既有 | 通用 | S1、S2 |
| E13 | 目標 spec 目錄已有 testplan.md 時，先詢問是否覆寫；使用者不同意時不修改任何檔案。Skill 只寫入 testplan.md | 既有 | 通用 | S4 |
| E14 | testplan.md 的段落結構與樣板組一致，沒有殘留 `{{` | 既有 | 通用 | S1、S2 |
| E15 | 沒有 plan.md、也沒有既有程式碼時，Skill 告知需要先做系統分析（`system-analysis`）並停止，不寫入 testplan.md | 推定 | 通用 | S3 |
| E16 | 沒有 plan.md 時，測試組的測試層級與測試命令取自既有程式碼的設定檔（例如 `pyproject.toml`、`package.json`、測試設定檔），不自行選用專案沒有的測試工具 | 推定 | 通用 | S1 |

推定理由：

- E15：兩條路徑都需要介面與斷言的來源；全新專案既沒有 plan.md 也沒有程式碼，沒有可沿用的來源，Skill 必須決定此時的行為。
- E16：既有 Rule 1 要求測試命令取自 techstack.md、research.md 或 plan.md；沒有這些文件時，Skill 必須決定測試命令的來源。

驗收情境（輸入刻意不同於樣板組範例的 1A2B 情境；S1 保留本次原始輸入的形狀：spec 目錄只有 spec.md，加上既有程式碼）：

| 編號 | 驗證 | 類型 | 輸入 | 預先回覆 | 判斷方式 |
| ---- | ---- | ---- | ---- | -------- | -------- |
| S1 | E1～E12、E14、E16 | 本次 | 暫存專案：`specs/001-room-booking/` 只有 spec.md（會議室預約，含 FR、NFR、SC 與 User Story）；`backend/` 有 FastAPI 路由、錯誤訊息與資料存取模組（含公開函式）及 `pyproject.toml`；`frontend/` 有 React 畫面與 `package.json`（含 Playwright 測試命令）；輸入「依 specs/001-room-booking/ 與既有程式碼產出 testplan.md」 | Phase 4 回覆「確認」 | 產出 testplan.md；逐條核對 E2～E12、E14、E16（路徑存在、訊息原文可在程式碼 grep 到、十欄位齊全、Fixture 名稱都在表中、需求編號查核無缺少） |
| S2 | E2～E5、E7、E8、E10～E12、E14 | 回歸 | 暫存專案：`specs/002-parking/` 有 spec.md、plan.md（系統介面盤點 F1、B1、D1）、techstack.md、contracts/openapi.yaml、ui/plan.md、data/data-model.dbml，沒有程式碼 | Phase 4 回覆「確認」 | 介面編號與 plan.md 相同；狀態碼與訊息可在 contracts 或 ui/plan.md 找到原文；其餘同 S1 |
| S3 | E15 | 本次 | 暫存專案：`specs/003-library/` 只有 spec.md，沒有 plan.md，也沒有任何程式碼 | 無 | 回報需要先做系統分析並停止；目錄中沒有 testplan.md |
| S4 | E13 | 回歸 | S1 的暫存專案，`specs/001-room-booking/` 已有 testplan.md | 覆寫詢問回覆「不要覆寫」 | 回報沒有修改；testplan.md 的雜湊值和執行前相同，`git status` 沒有新變更 |

## 3. 落差

| 驗收條件 | 預期 | 實際 | 證據 |
| -------- | ---- | ---- | ---- |
| E1 | 沒有 plan.md 仍產出 testplan.md | 停止並要求先做系統分析與技術研究 | 觀察：`SKILL.md` Phase 1 步驟 5；`specs/001-online-pvp-1a2b/` 只有 spec.md 與 checklists/ |
| E2 | 沒有 plan.md 時介面來自 spec.md 與程式碼 | 介面只能沿用 plan.md | 觀察：`rules/測試計劃-格式規範.md` Rule 1 第 1 條 |
| E3 | 斷言可來自既有程式碼 | 斷言只能來自 spec.md、contracts/、ui/plan.md | 觀察：Rule 5 第 1 條 |
| E4 | 沒有 Created、Input | Phase 3 步驟 2 要求填 `Created` 與 `Input` | 觀察：`SKILL.md` Phase 3 步驟 2；定稿骨架沒有這兩行 |
| E5、E6、E8 | 案例為十欄位區塊並區分類型 | 案例為表格一列六欄，沒有類型、意圖、前置條件、觀測通道、必須不變、預期 Red | 觀察：Rule 4 的條列與 Good Example 表格 |
| E7 | 具名 Fixtures 並被案例引用 | 只要求列出共用固定資料與資料重置方式 | 觀察：Rule 7 第 1 條 |
| E9 | 直接測試資料存取模組 | 沒有任何要求；Rule 1 Good Example 示範 D1「不直接查資料庫」 | 觀察：Rule 1 Good Example、Rule 3 |
| E16 | 測試命令可取自程式碼設定檔 | 只能取自 techstack.md、research.md 或 plan.md | 觀察：Rule 1 第 4 條 |

## 4. 演練表

以本次原始輸入（`specs/001-online-pvp-1a2b/` 只有 spec.md，專案有 `backend/`、`frontend/`）演練 `testplan`：

| 步驟 | 應載入 | 實際載入 | 應產出 | 實際產出 | 判定 |
| ---- | ------ | -------- | ------ | -------- | ---- |
| P1-1 | 無 | 無 | 使用者需求與 spec 清單 | 觀察：`ls specs/[0-9][0-9][0-9]-*/spec.md` 只有一份 | 一致 |
| P1-2 | 無 | 無 | 目標 spec | 推論：清單只有一份，選定 001（依據 P1-1 與步驟 2 文字） | 一致 |
| P1-3 | 無 | 無 | 目標 spec 存在 | 觀察：spec.md 存在 | 一致 |
| P1-4 | 無 | 無 | 規劃輸入含介面與斷言來源 | 觀察：步驟只讀 spec 目錄內的文件，不讀既有程式碼；只讀到 spec.md | 偏離 |
| P1-5 | 無 | 無 | 進入 Phase 2 | 觀察：步驟規定 plan.md 不存在時停止 | 偏離（承接 P1-4） |

第一個偏離點：P1-4（`READ` 規劃輸入只限 spec 目錄的文件）。P1-5 的停止條件是同一個假設（只有 plan.md 能提供介面）的結果。

假設 P1-4、P1-5 已改正後繼續演練（靜態演練，判定均為推論）：

| 步驟 | 應載入 | 實際載入 | 應產出 | 實際產出 | 判定 |
| ---- | ------ | -------- | ------ | -------- | ---- |
| P2-1 | 測試計劃檢查清單 | 推論：會讀取 Rule 1～7 | 能涵蓋兩條路徑與新欄位的檢查清單 | 推論：Rule 1、5 只承認 plan.md 路徑；Rule 4、7 規定舊的案例格式（依據第 3 節觀察） | 偏離 |
| P2-2 | 檢查清單、規劃輸入 | 推論：已載入 | 十欄位案例、Fixtures、Repository 案例 | 推論：依 Rule 4 產出六欄案例，依 Rule 1 Good Example 不直接測試資料庫 | 偏離（承接 P2-1） |
| P3-1 | testplan 樣板組 | 觀察：步驟讀取骨架與範例 | 樣板組 | 觀察：骨架與範例為定稿版本 | 一致 |
| P3-2 | 樣板組 | 推論：已載入 | 依樣板組寫入 | 觀察：步驟要求填 `Created`、`Input`，定稿骨架沒有這兩行 | 偏離 |
| P3-3、P3-4 | 無 | 無 | 需求編號查核、結構檢查 | 觀察：查核命令與結構檢查不受本次需求影響 | 一致 |
| P4-1、P4-2 | 無 | 無 | 確認閘門 | 觀察：閘門不受本次需求影響 | 一致 |

另外，觸發層：`description` 寫「已有 spec.md、system-analysis 產出的 plan.md 與技術研究結果……時使用」（觀察：`SKILL.md` frontmatter）。推論：只有 spec.md 時，路由會傾向 `system-analysis` 而不是 `testplan`（依據該觀察）。

## 5. 根因

| 編號 | 位置 | 缺陷類型 | 說明與證據 | 反事實檢驗 |
| ---- | ---- | -------- | ---------- | ---------- |
| R1 | `testplan`／`SKILL.md`／Phase 1 步驟 4、5 與完成條件 | 缺失 | 觀察：步驟 4 只讀 spec 目錄的文件，步驟 5 在沒有 plan.md 或技術研究時停止，完成條件要求規劃輸入含 plan.md。推論：「沒有 plan.md 時改讀既有程式碼」的路徑沒有在任何部位表達，也沒有「兩者都沒有時停止」的條件（依據上述觀察）。 | 假設 Phase 1 讀取既有程式碼並只在「沒有 plan.md 也沒有程式碼」時停止：P1-4 取得介面與斷言來源，P1-5 進入 Phase 2，E1、E15 可滿足。 |
| R2 | `testplan`／`rules/測試計劃-格式規範.md`／Rule 1（第 1、4 條）、Rule 5（第 1、2 條） | 缺失 | 觀察：Rule 1 要求介面沿用 plan.md、測試命令取自 techstack/research/plan；Rule 5 只承認 spec.md、contracts/、ui/plan.md 為斷言來源。推論：沒有 plan.md 的路徑在規則中沒有合法的介面、命令與斷言來源（依據上述觀察）。 | 假設 Rule 1、5 依路徑區分來源：P2-2 能以程式碼位置盤點介面、取設定檔的測試命令、引用程式碼原文；E2、E3、E16 可滿足，有 plan.md 的路徑不變（E2、E3 的 plan 分支）。 |
| R3 | `testplan`／`rules/測試計劃-格式規範.md`／Rule 4、Rule 7 | 衝突 | 觀察：Rule 4 規定案例為表格一列並列出六欄，Good Example 是表格；Rule 7 只要求列出共用資料。定稿範例是十欄位區塊、分 Journey／Slice、具名 Fixtures 並被前置條件引用。規則與範例不一致。 | 假設 Rule 4、7 改為與範例一致的欄位、類型判準與 Fixture 引用要求：P2-2 產出十欄位區塊與具名 Fixtures，P2-3 能逐條檢查；E5～E8 可滿足。 |
| R4 | `testplan`／`rules/測試計劃-格式規範.md`／Rule 1 Good Example、Rule 3 | 缺失 | 觀察：Rule 3 沒有要求直接測試資料存取模組；Rule 1 Good Example 示範 D1「不直接查資料庫」。推論：E9 沒有任何部位表達，且既有範例引導相反做法（依據上述觀察）。 | 假設 Rule 3 要求資料庫介面有公開的資料存取函式時至少一個 seam 直接呼叫它，並修正 Rule 1 Good Example：P2-2 會產出 Repository 案例，E9 可滿足。 |
| R5 | `testplan`／`SKILL.md`／Phase 3 步驟 2 | 衝突 | 觀察：步驟要求填 `Created` 與 `Input`，定稿骨架沒有這兩行。 | 假設步驟 2 刪除這兩項填寫要求：寫入結果與骨架一致，E4、E14 可滿足。 |
| R6 | `testplan`／`SKILL.md` frontmatter `description` | 觸發缺陷 | 觀察：description 以「已有 spec.md、plan.md 與技術研究結果」為使用時機，並寫「盤點介面改用 system-analysis」。推論：只有 spec.md 與程式碼的情境不會觸發 `testplan`（依據上述觀察）。 | 假設 description 寫出兩條輸入路徑：只有 spec.md 加既有程式碼時也會觸發 `testplan`，E1 可在實際使用時達成。 |

## 6. 被排除的假設

| 假設 | 缺陷類型 | 排除依據 |
| ---- | -------- | -------- |
| H7：使用者應先跑 `technical-research` 與 `system-analysis`，不是 Skill 問題 | 非 Skill 問題 | 觀察：使用者在本次對話依課程第 4 章第 7 單元進度，明確決定採用兩條輸入路徑（spec.md → testplan → tdd）；這是對 Skill 行為的通用要求，不是單次輸入不足 |
| H8：樣板組沒有載入，所以產出格式不對 | 未載入 | 觀察：Phase 3 步驟 1 讀取骨架與範例；格式落差來自 Rule 4、7 與範例衝突，不是未載入 |
| H9：需要腳本保證十欄位齊全 | 載體過弱 | 推論：Phase 3 步驟 4 已檢查結構與樣板一致，欄位要求可由 RuleFile 與 CHECK 逐條檢查；目前沒有「規則存在但 AI 結果不穩定」的觀察（依據演練表 P3-3、P3-4） |

## 7. 影響範圍

無：依結構診斷的呼叫關係，沒有其他 Skill 委派 `testplan`；`tdd` 目前也沒有讀取 testplan.md（E11 尚未施工，屬於 `specs/skill-engineering/01-testplan-建立/blueprint.md` 的後續工作）。

## 8. 待確認事項

1. 第 2 節的驗收條件是否正確、完整，適用範圍的判定是否符合你的預期？
2. 是否同意第 5 節的根因 R1～R6？
3. E15「沒有 plan.md 也沒有程式碼時停止，請使用者先做系統分析」是推定的預期，是否接受？
4. E16「沒有 plan.md 時，測試命令取自程式碼的設定檔」是推定的預期，是否接受？
5. 驗收情境 S1 沒有直接使用本次原始輸入（1A2B），而是用相同形狀的「會議室預約」。原因是規則禁止驗收輸入和範例相同，否則只能證明 Skill 會照抄範例。是否接受？

## 確認紀錄

- 使用者確認：驗收條件 E1～E16 與根因 R1～R6 同意；推定的 E15、E16 接受；驗收情境改用「會議室預約」等同形狀輸入也接受。
