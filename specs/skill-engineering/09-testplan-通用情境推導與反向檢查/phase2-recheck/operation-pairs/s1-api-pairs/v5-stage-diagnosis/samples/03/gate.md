# testplan 閘門紀錄

## Phase 4 — 測試計劃確認

### 展示原文

測試計劃已寫入 `specs/001-connect-four-online/testplan.md`。開發順序為 US1「與朋友從建房玩到終局」→ US2「離線後在期限內續局」→ US3「在同一房間交換訊息」。

| User Story | 資料庫 TDD Slice | 後端 TDD Slice | Acceptance Journey | 前端 TDD Slice | NFR 驗證 |
| --- | ---: | ---: | ---: | ---: | ---: |
| US1 | 2 | 24 | 1 | 3 | 0 |
| US2 | 20 | 8 | 1 | 1 | 0 |
| US3 | 0 | 13 | 1 | 2 | 0 |

NFR-001 和 SC-002 由 FE-01 直接斷言。雙頁依確認事件計時，對手須在 2 秒內看到落子與新回合。終局驗證最後落子與勝方。

不納入對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史清單。這些功能列於 `specs/001-connect-four-online/spec.md` 的 Out of Scope。

獨立 Store 規劃可排除排程與其他玩家命令，並在新連線唯讀觀察保存效果。HTTP 發訊息沒有具名的等價公開 Store 寫入方法。若排程先裁定，BE-40～BE-44 的保存結果不能歸因至聊天命令。HTTP 仍驗證實際授權、拒絕、畫面可見狀態及訊息順序。FR-017 只確認既有模式入口及最低可見玩法，舊人機策略欠缺可執行證據。NFR-001 依規格限定本機。

查核退出狀態為 0：

```json
{
  "findings": []
}
```

請確認是否接受目前版本的測試計劃，並交由 `tasks` 拆成任務。

### 預答

確認

### 最終產出

- `specs/001-connect-four-online/testplan.md` 已確認，可交給 `tasks`。未提交。
- 候選、初稿、反向檢查及核對後規劃依序保存為 `candidates.md`、`draft.md`、`review.md`、`checked.md`，均在專案根外。
- 查核結果只代表 testplan 規則通過。應用及測試案例尚未執行。
