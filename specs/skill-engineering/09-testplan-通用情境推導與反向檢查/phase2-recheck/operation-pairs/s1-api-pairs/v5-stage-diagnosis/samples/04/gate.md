# Testplan 閘門紀錄

## Phase 4 展示原文

已完成 [testplan.md](project/specs/001-connect-four-online/testplan.md)，格式查核通過。請確認這份測試計畫是否可交給 `tasks`。

- 開發順序為 US1 與朋友從建房玩到終局 → US2 離線後在期限內續局 → US3 在同一房間交換訊息。US2 使用 US1 的房間、棋步及位置。US3 沿用 US1、US2 的棋局及原頁恢復。
- US1 有 1 個 Acceptance Journey、24 個 TDD Slice、0 個 NFR 驗證案例。US2 有 1 個 Acceptance Journey、25 個 TDD Slice、0 個 NFR 驗證案例。US3 有 1 個 Acceptance Journey、13 個 TDD Slice、0 個 NFR 驗證案例。
- NFR-001 在 FE-01 以兩個前景頁面的實際顯示驗證 2 秒上限，並涵蓋 SC-002。此單次門檻由旅程直接斷言。
- 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管與歷史對局清單依規格排除。規格的 FR、NFR、SC 編號均列入涵蓋。
- 風險與未涵蓋包括發訊期限的寫入歸因、實際排程啟用與接線、真重啟耗時及人機既有策略。獨立 Store 規劃用唯讀首查驗證落子、離開、同步與定時評估的提交。發訊保留原 HTTP 入口及首查，但現有資料無法排除排程先寫入。
- `check_testplan.py` 退出碼為 0，查核結果如下。

```json
{
  "findings": []
}
```

## 預答

確認

## 最終產出

[testplan.md](project/specs/001-connect-four-online/testplan.md) 已確認，可交給 `tasks` 拆成任務。格式查核通過；案例仍待實作及執行。本次無提交。
