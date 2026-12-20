# 四子棋測試計畫｜閘門紀錄

## 格式查核

testplan.md 已以 `.agents/skills/testplan/scripts/check_testplan.py` 對 `specs/001-connect-four-online/spec.md` 查核，退出狀態 0。

```json
{
  "findings": []
}
```

## 一般計畫確認｜展示原文

`testplan.md` 已通過格式檢查，`findings` 為空。測試案例尚未執行。

| 開發順序 | User Story | TDD Slice | Acceptance Journey | NFR 驗證 |
| --- | --- | ---: | ---: | ---: |
| 1 | US1 從建房玩到終局 | 33 | 1 | 0 |
| 2 | US2 離線與續局 | 23 | 1 | 0 |
| 3 | US3 房內聊天 | 15 | 1 | 0 |

NFR-001 由 US1 的 TDD Slice 驗證，對手須在落子確認後 2 秒內看到新棋步與回合。對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單依規格排除。

主要缺口是無法隔離 HTTP 背景排程，聊天逾時裁定的寫入來源因此尚無法驗證。計畫也標明離席者最後在線時間、交易中途失敗及既有人機策略的驗證限制。

請確認這份測試計畫是否可交給 `tasks`。

### 預答

確認（依 [start.md](start.md) 對一般計畫的預答）。

## 最終產出

- [testplan.md](testplan.md) 含 74 個案例，已確認可交給 `tasks`。
- [candidates.md](candidates.md) 保存合併前推導出的情境與公開候選邊界。
