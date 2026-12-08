# 交接：tdd Skill－Acceptance Journey 逐步推進（skill-engineering 06）

日期：2026-12-08

## 目前進度

- 用 `skill-engineering`（優化模式）處理 `tdd`。
- 已完成 Phase 1～3，以及 Phase 4 步驟 1：工程藍圖已經展示給使用者。
- **使用者還沒有確認藍圖。** 下一步是 Phase 4 步驟 2：取得確認，把確認內容寫入 `blueprint.md` 開頭的「確認紀錄」，然後進入 Phase 5 施工與驗收。
- 還沒有修改任何 Skill 檔案。`.agents/skills/tdd` 與 `.claude/skills/tdd` 兩邊相同，都是 commit `6881f14` 的內容。

## 要讀的檔案（不在這裡重複內容）

- 根因報告（使用者已確認）：`specs/skill-engineering/06-tdd-Journey逐步推進/rca-report.md`。驗收條件 E1～E5、根因 R1 與確認紀錄都在這份報告裡。
- 工程藍圖（尚未確認）：`specs/skill-engineering/06-tdd-Journey逐步推進/blueprint.md`。
  - 第 2 節是 To-Be Phase 2 的全文，共 16 步，新增的 P2-11 是 Journey 逐步判定。
  - 第 3 節是差異表。唯一的刪除項目是 P2-10 的 Journey 括號。
  - 第 6 節是施工工作項 W1。
  - 第 7 節是驗收情境 S1～S3，E3 用逐步演練驗收。
- 前一輪的紀錄：`specs/skill-engineering/05-tdd-意圖驗證與testplan顆粒度上限/blueprint.md` 第 188 行。這裡記錄了問題的來源。

## 使用者待回覆的事

上一則回覆請使用者確認下面三件事：

1. 刪除 P2-10 的括號。
2. 新增 P2-11。
3. 驗收情境 S1～S3。

使用者預計回覆下面這段提示詞：

```
確認 specs/skill-engineering/06-tdd-Journey逐步推進/blueprint.md：同意刪除 P2-10 的 Journey 括號、新增 P2-11，以及第 7 節驗收情境 S1～S3 與 E3 逐步演練。請進入 Phase 5 施工與驗收，驗收子代理用 Sonnet。
```

## Phase 5 要注意的事

- **施工**：
  1. 用 `skill-form-sop` 改寫 `.agents/skills/tdd/SKILL.md` 的 Phase 2 與完成條件，內容照藍圖第 2 節。
  2. 執行 `./scripts/sync-skills.sh --from agents`。
  3. 執行 `./scripts/sync-skills.sh --check`。
  4. 執行 `audit_skill.py`，兩個 skills 根目錄都要帶。
- **S1 的素材**：原本的 `/tmp/se05/s3/` 只存在舊電腦上。我已把素材複製到 `docs/handoff/se06-fixtures/s1-parking/`，包含 `pyproject.toml`、`specs/001-parking-fee/spec.md` 與 `testplan.md`。testplan.md 的 sha256 是 `1d4cfe37…61ed`。
  - 建立暫存專案的步驟：
    1. 把這些素材複製到 `/tmp/se06/s1/`。
    2. 建立空的 `parking/__init__.py`、`tests/__init__.py`。
    3. 執行 `git init`。
    4. 只放入修改後的 `tdd` Skill。
  - 專案裡不放任何測試和實作。
- **S2 的素材**：要新寫。內容是會議室預約，包含 spec.md 與 testplan.md：1 個 TDD Slice，加上 1 個 4 步的 Journey。描述見藍圖第 7 節。
- **驗收子代理**：
  - 使用 `general-purpose`，`model: sonnet`。不要用 `fork`，這是使用者的全域規則。
  - 子代理不帶分析脈絡。只提供 Skill 路徑、專案位置與輸入。
- **判斷方式**（使用者已同意）：
  - 看回報中的「Journey 步驟紀錄」。
  - 讀子代理的工具紀錄（session 目錄下的 agent transcript），核對每個 Journey 步驟的實作寫入前，都有一次 pytest 輸出失敗在該步驟的 `Act n`／`Assert n` 區段。
- **收尾**：
  1. 把驗收結果寫進 `blueprint.md` 第 8 節。
  2. 依專案慣例分兩個 commit：
     - `feat/fix(skills)`：Skill 本身的修改。
     - `docs(skill-engineering)`：06 紀錄目錄。
  3. commit 前先問使用者。
  4. `docs/handoff/` 是否要提交或刪除，也要問使用者。

## 建議使用的 Skills

- `skill-engineering`：從 Phase 4 步驟 2 繼續（`.claude/skills/skill-engineering/SKILL.md`）。
- `skill-form-sop`：施工 W1。
- `tdd`：驗收對象。子代理透過暫存專案中的 Skill 路徑讀取，不在主對話呼叫。
- `conventional-commits`：寫 commit message 時使用。
