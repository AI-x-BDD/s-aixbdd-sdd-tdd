# 工程藍圖：testplan－前置條件規則與範例衝突

- 模式：優化
- 紀錄目錄：`specs/skill-engineering/04-testplan-前置條件規則與範例衝突/`
- 根因報告：`rca-report.md`（R1）
- 確認紀錄：使用者在對話中指定了唯一的修改內容（Rule 7 第 3 條的新寫法與更新 Good／Bad Example），並確認範例定稿（sha256 `c17c8577…a91a`）；藍圖只記錄該修改，沒有額外設計，視為確認

## 1. 驗收條件

同 `rca-report.md` 第 2 節 E1～E6，沒有推定項目。

## 2. To-Be

- `SKILL.md`、骨架 `templates/testplan.md` 不變。
- 範例 `templates/testplan.example.md` 已由 artifact-to-skill-engineering Phase 2 重新定稿：新增 Fixture「空資料庫」「Repository 中的小明」「Repository 中的小華」「Repository 中的等待中房間」「未進入平臺的瀏覽器」「同房的瀏覽器玩家」「小華已準備的同房玩家」「已開局的瀏覽器玩家」；BE-34～BE-36 改為引用環境段「斷線時限」；BE-38 改寫為後端實際步驟。
- `rules/測試計劃-格式規範.md` Rule 7：第 3 條改為以 Fixture、接續案例或環境段項目為起點，之後可加本案例的具體步驟；新增第 4 條「兩個以上案例相同的前置步驟必須抽成 Fixture」；Good Example 示範三種起點，Bad Example 示範引用不存在、重複未抽出與沒有起點。

## 3. 差異表

| 元素 | 動作 | 內容 | 追溯 |
| ---- | ---- | ---- | ---- |
| Rule 7 第 3 條 | 修改 | 「只能引用」改為三種起點加本案例具體步驟 | R1、E1、E3 |
| Rule 7 第 4 條 | 新增 | 重複步驟必須抽成 Fixture。新增理由：既有條列沒有表達 E2，改寫第 3 條會把兩種判斷混在一句 | R1、E2 |
| Rule 7 Good／Bad Example | 修改 | 加入案例前置條件的正反示範 | E1～E3、E5 |
| 範例 | 修改（已定稿） | 見第 2 節 | E5 |
| 其他所有元素 | 保留 | 02 的藍圖已追溯 | 02 E1～E17 |

## 4. 淨增減

Phase、步驟、RuleFile、Rule、樣板組、腳本數量都不變；Rule 7 條列 4 → 5。

## 5. 約束分配

| 編號 | 約束 | 存放位置 | 理由 |
| ---- | ---- | -------- | ---- |
| C18a | 前置條件的起點與本案例步驟 | Rule 7 第 3 條 | 需要判斷，骨架無法保證 |
| C18b | 重複步驟抽成 Fixture | Rule 7 第 4 條 | 需要跨案例比對，同主題 |

## 6. 施工工作項

| 順序 | 工作項 | 執行者 | 目標 | 狀態 |
| ---- | ------ | ------ | ---- | ---- |
| 1 | W1 | `skill-form-rule` | Rule 7 條列與 Good／Bad Example | 已完成 |

## 7. 驗收情境

同 `rca-report.md` 第 2 節 S1、S2。另以前置條件檢查腳本（`/tmp/tp4/check_pre.py`）檢查定稿範例（E5）。

## 8. 驗收結果

- 施工後結構診斷：`audit_skill.py --skill testplan` errors 0、warnings 0；`sync-skills.sh --check` 兩邊一致。
- E5：以新 Rule 7 檢查定稿範例：54 個案例、16 個 Fixture，違規 0，重複未抽出 0。
- 驗收方式：每個情境在 `/tmp/tp4/<情境>/` 建立獨立 git 專案；子代理為 Sonnet（`general-purpose`，推理強度 medium），不帶分析脈絡；執行者再以前置條件檢查腳本核對產出。

| 情境 | 結果 | 依據 |
| ---- | ---- | ---- |
| S1 | 通過 | 26 個案例、10 個 Fixture：起點違規 0、引用不存在 0、重複未抽出 0（E1～E3）；十欄位齊全；需求編號查核沒有「缺少」（E6）；只新增 testplan.md |
| S2 | 通過 | 10 個案例、4 個 Fixture：違規 0、重複未抽出 0；FE-03 示範「Fixture + 本案例步驟」；需求編號查核沒有「缺少」；只新增 testplan.md |

- artifact-to-skill-engineering 溯源檢查：範例雜湊仍為 `c17c8577…a91a`；SKILL.md Phase 3 步驟 1 載入骨架與範例；templates/ 沒有第二組樣板。
