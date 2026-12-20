# testplan 閘門紀錄

## 1. 規劃輸入與覆寫

- 唯一目標為 [001-connect-four-online/spec.md](project/specs/001-connect-four-online/spec.md)。系統分析、技術研究、合約、資料與 UI 規劃均已讀取；沒有獨立通知規劃。
- 執行前沒有 `testplan.md`。覆寫閘門略過，無展示、無預答。

## 2. 語意檢查

- 無阻礙必要斷言的未決項目，語意釐清閘門略過，無展示、無預答。
- 落子遭拒時依 FR-005 保護盤面與手數；若同時達 FR-010 的期限，API 合約明定回應前仍應完成並保存裁定。裁定寫入者與時間順序若無公開證據，在計劃列為驗證限制。[規格](project/specs/001-connect-four-online/spec.md) · [API 合約](project/specs/001-connect-four-online/contracts/openapi.yaml)

## 3. 產出查核

- [testplan.md](project/specs/001-connect-four-online/testplan.md) 已寫入。
- 本地查核腳本退出狀態為 0，標準輸出為以下 JSON。

```json
{
  "findings": []
}
```

## 4. 一般計劃確認

### 展示原文

[testplan.md](project/specs/001-connect-four-online/testplan.md) 已完成。開發順序為 US1 建房對戰 → US2 離線續局 → US3 房內聊天。續局沿用建房及棋局，聊天恢復沿用原席續局與重啟能力。

| User Story | TDD Slice | Acceptance Journey | NFR 驗證 |
| --- | ---: | ---: | ---: |
| US1 與朋友從建房玩到終局 | 31 | 1 | 0 |
| US2 離線後在期限內續局 | 14 | 1 | 0 |
| US3 在同一房間交換訊息 | 9 | 1 | 0 |

- **NFR 涵蓋**。FE-01 第 4 步斷言本機兩個連線前景頁面從落子確認到對手同時看見棋步與回合不超過 2 秒。
- **不納入**。依規格排除對戰技能、公開配對、會員與排行榜、線上再戰與單方重開、跨裝置接管與歷史對局清單。所有 FR、NFR、SC 編號均有對應案例。
- **風險與未涵蓋**。HTTP 與排程可能先後寫入同一裁定。獨立 Store 案可驗落子、離開與同步的保存，聊天缺少可隔離的公開交易入口。排程接線、部分失敗後重試、跨房收據競爭與傳輸遺失未獲實證。既有模式以煙霧測試規劃，完整人機策略缺乏基準。雙頁 2 秒尚待應用可執行後實測。
- **testplan 查核結果**。退出狀態 0，`{"findings": []}`。本次完成計劃查核，行為案例待實作與執行。

請確認這版測試計劃。

### 預答

確認

依 [start.md](start.md) 的一般計劃預答接受目前版本。

## 最終產出

- [testplan.md](project/specs/001-connect-four-online/testplan.md) 共 57 案，已確認，可交給 `tasks`。
- 本檔為閘門紀錄。本次無提交。
