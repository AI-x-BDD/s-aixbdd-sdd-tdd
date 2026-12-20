# testplan 閘門紀錄

## 1. 規劃輸入

唯一目標為 `project/specs/001-connect-four-online/spec.md`。規格、系統分析、技術研究、HTTP 合約、資料模型及 UI 規劃齊備。沒有既有 `testplan.md`，覆寫閘門略過，未使用預答。

## 2. 語意檢查

依規格 FR-010 與 HTTP 合約的跨端點規則，滿 30 秒的到期裁定應在受影響命令回應前生效並保存。拒絕命令仍須保留棋步及在線時間，裁定依當時雙方的資格與在線狀態判定。HTTP 案例的寫入來源及排程隔離限制已列入測試計畫。依適用的規格和合約取得必要斷言，未開啟語意澄清閘門，未使用預答。

## 3. 產出查核

`uv run --script scripts/check_testplan.py` 使用本機環境離線執行並以零退出。標準輸出原文如下。

```json
{
  "findings": []
}
```

## 4. 一般計畫確認

### 展示原文

[四子棋線上雙人對戰測試計畫](project/specs/001-connect-four-online/testplan.md)已通過格式與需求對照查核，`findings` 為空。

| 開發順序 | User Story | TDD Slice | Acceptance Journey | NFR 驗證 |
| --- | --- | ---: | ---: | ---: |
| 1 | US1 建房到終局 | 26 | 1 | 0 |
| 2 | US2 離線續局 | 20 | 1 | 0 |
| 3 | US3 房內聊天 | 12 | 1 | 0 |

- NFR-001 由 FE-01 逐手驗證，對手頁須在落子確認成功後 2 秒內顯示棋步及新回合。
- 所有編號需求均有對應案例。首版範圍排除對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單。
- 待驗證項包括 HTTP 裁定的寫入來源、定時交易部分失敗後的回滾，以及既有人機策略等價性。

請確認是否可交給 `tasks` 拆解。

### 預答原文

> 確認

預答來源為 [start.md](start.md)，適用於一般計畫展示。

### 最終產出

[測試計畫](project/specs/001-connect-four-online/testplan.md)已確認，可交給 `tasks`。其中有 58 個 TDD Slice、3 個 Acceptance Journey。格式與需求對照查核零項發現，對局案例尚待實作與執行。
