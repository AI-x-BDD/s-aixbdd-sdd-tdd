# 四子棋線上雙人對戰｜testplan 閘門

## Phase 1 規劃輸入

唯一符合規格路徑為 `specs/001-connect-four-online/spec.md`。已載入同目錄的 plan.md、techstack.md、research.md、contracts/openapi.yaml、data/data-model.dbml 及 ui/plan.md。沒有 notification/plan.md，也沒有既有 testplan.md。略過覆寫閘門，未使用預答。

## Phase 2 語意檢查與階段文件

OpenAPI 通用規則及 moves 條文明確要求先依原時間完成期限裁定，含被拒絕的操作。受保護的棋步與手數不能改，期限裁定可依獨立規則改變。與 FR-010、同步、離開及 D3 核對後，所需的業務斷言可決定。能力缺口已列在風險段。未觸發待決閘門，未使用預答。

依序保存 candidates.md、draft.md、review.md、checked.md。

## Phase 3 機械查核

`specs/001-connect-four-online/testplan.md` 已寫入。指定的 checker 退出狀態為 0。標準輸出如下。

```json
{
  "findings": []
}
```

## Phase 4 一般計畫確認閘門

### 展示原文

> 測試計劃已寫入 `specs/001-connect-four-online/testplan.md`。
>
> 開發順序是 US1「與朋友從建房玩到終局」、US2「離線後在期限內續局」、US3「在同一房間交換訊息」。US2 使用 US1 的房間與棋局。US3 使用同房棋局和原身分續局。
>
> | User Story | TDD Slice | Acceptance Journey | NFR 驗證 |
> | --- | ---: | ---: | ---: |
> | US1 | 28 | 1 | 0 |
> | US2 | 42 | 1 | 0 |
> | US3 | 13 | 1 | 0 |
>
> NFR-001 由 FE-01 在兩個本機前景頁面量測。落子確認後，對手須在 2 秒內同時看到棋子與新回合。規格列出的 24 個需求編號與 15 個故事驗收情境均可追到案例。
>
> 公開配對、會員、排行榜、對戰技能、線上再戰、單方重開、跨裝置接管與歷史對局清單依規格排除。所有 FR、NFR 與 SC 均有案例。
>
> 風險包括 HTTP 聊天可能由排程先完成期限裁定、等待狀態缺獨立儲存讀取、真 MySQL 指定斷點故障控制未查證、既有人機策略缺少基線。計劃保留相關的畫面、HTTP 或保存結果斷言，並標出無法歸因或未驗範圍。
>
> testplan 查核結果為 `{"findings":[]}`。此結果是計劃文件查核。請明確確認本版測試計劃。

### 預答

> 確認

### 最終產出

`specs/001-connect-four-online/testplan.md` 已確認，可交給 `tasks` 拆成任務。沒有執行 `tasks`。未提交。
