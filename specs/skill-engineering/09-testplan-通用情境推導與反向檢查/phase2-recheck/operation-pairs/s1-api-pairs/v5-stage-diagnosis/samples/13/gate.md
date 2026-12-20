# Testplan 閘門紀錄

## Phase 4 一般計畫確認

### 展示原文

已完成 [testplan.md](project/specs/001-connect-four-online/testplan.md)，共 69 個案例。

| 開發順序 | User Story | Acceptance Journey | TDD Slice | NFR 驗證 |
| --- | --- | ---: | ---: | ---: |
| 1 | US1 與朋友從建房玩到終局 | 1 | 27 | 0 |
| 2 | US2 離線後在期限內續局 | 1 | 24 | 0 |
| 3 | US3 在同一房間交換訊息 | 1 | 15 | 0 |

- NFR-001 由 FE-05 量測對手顯示落子與新回合的時間，門檻為 2 秒。每筆可直接判定，採 TDD Slice。
- 規格內的 FR、NFR、SC 都已列入涵蓋表。對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管與歷史對局清單依規格範圍排除。
- 風險與未涵蓋。獨立 Store 案例以首次唯讀確認落子、離房和同步的逾時結果，排除背景補寫。聊天只有 HTTP 公開命令，排程控制能力尚未確認，無法單獨證明回應前裁定由聊天命令提交。既有人機的詳細規則缺少可執行參考，回歸涵蓋入口、正常落子及輪替。實際測試留待實作後執行。
- 查核程式退出狀態為 0，原始標準輸出如下。

```json
{
  "findings": []
}
```

請明確確認這一版測試計畫，或指出要修改的項目。

### 預答原文

確認

## 最終產出

[project/specs/001-connect-four-online/testplan.md](project/specs/001-connect-four-online/testplan.md) 已取得本輪預答確認，可交給 `tasks` 拆成任務。
