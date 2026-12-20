# testplan 閘門紀錄

## Phase 1｜規劃輸入

- 唯一符合的規格為 `specs/001-connect-four-online/spec.md`。同目錄有 `plan.md`、`research.md`、`techstack.md`、HTTP 合約、DBML 與 UI 規劃。沒有既有 `testplan.md`，略過覆寫確認。

## Phase 2｜必要斷言

- FR-005 的拒絕保住原盤、手數與原行棋結果。OpenAPI 共同說明及 `playMove` 明定獨立適用的 FR-010 裁定仍須在回應前保存。依當時席位及期限驗證兩項效果。5 秒與 30 秒的門檻含等於；只有合法同步續期。
- 來源已界定本次案例的必要結果。跳過業務待決閘門。HTTP 中背景排程會干擾保存歸因，屬測試控制與觀測限制。
- 階段產物按序保存為同層 `candidates.md`、`draft.md`、`review.md`、`checked.md`。

## Phase 3｜格式查核

`check_testplan.py` 退出狀態 0，標準輸出如下。

```json
{
  "findings": []
}
```

## Phase 4｜確認展示原文

[四子棋線上雙人對戰測試計劃](specs/001-connect-four-online/testplan.md)已完成規劃與格式查核。開發順序為 US1 建房到終局、US2 離線與續局、US3 房內訊息。

| User Story | Acceptance Journey | TDD Slice | NFR 驗證 |
| --- | ---: | ---: | ---: |
| US1 與朋友從建房玩到終局 | 1 | 27 | 0 |
| US2 離線後在期限內續局 | 1 | 26 | 0 |
| US3 在同一房間交換訊息 | 1 | 14 | 0 |

- **NFR 涵蓋**：FE-01 逐手量測，兩個前景頁面在本機且無額外延遲時，對手自確認成功起 2 秒內看到落子與新回合。
- **不納入**：規格排除技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管與歷史對局清單。每個 FR、NFR、SC 均對應計劃案例。
- **風險與未涵蓋**：B2／B3 的 Store 案可隔離其他寫入者，HTTP 仍有背景排程可能先寫；B4 缺同等獨立公開寫入入口，無法證明由訊息請求自身在回應前提交逾時裁定。另欠缺可核對的排程失敗注入能力。參考摘錄尚無可執行應用。
- **查核結果**：退出狀態 0，`{"findings":[]}`。查核範圍為計劃格式及覆蓋索引，應用行為待實作測試。

請明確確認此版本的測試計劃。

## Phase 4｜預答

確認

## 最終產出

`specs/001-connect-four-online/testplan.md` 已確認，可交給 `tasks` 拆成任務。本次完成第 4 階段，未執行 `tasks`，亦未提交。
