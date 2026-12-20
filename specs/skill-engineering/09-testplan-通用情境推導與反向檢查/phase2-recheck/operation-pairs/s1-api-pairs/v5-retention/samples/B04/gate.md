# 測試計劃閘門紀錄

## Phase 1｜規劃輸入

唯一目標為 `specs/001-connect-four-online/spec.md`。同目錄有 plan.md、techstack.md、research.md、contracts/openapi.yaml、data/data-model.dbml 和 ui/plan.md。notification/plan.md 與既有 testplan.md 缺席。依 SOP 略過覆寫閘門，無展示或預答。

## Phase 2｜語意與案例

選案前未發現阻礙必要斷言的待決業務決定，依 SOP 略過待決閘門，無展示或預答。按完成當時的順序保存 [candidates.md](candidates.md)、[draft.md](draft.md)、[review.md](review.md)、[checked.md](checked.md)。

## Phase 3｜文件查核

`check_testplan.py` 返回狀態 0，標準輸出為：

```json
{
  "findings": []
}
```

## Phase 4｜測試計劃確認

### 展示原文

測試計劃已通過文件查核，`findings` 為空。確認版本位於 `specs/001-connect-four-online/testplan.md`。

| 開發順序 | User Story | Acceptance Journey | TDD Slice | NFR 驗證 |
| --- | --- | ---: | ---: | ---: |
| 1 | US1 與朋友從建房玩到終局 | 1 | 29 | 0 |
| 2 | US2 離線後在期限內續局 | 1 | 23 | 0 |
| 3 | US3 在同一房間交換訊息 | 1 | 14 | 0 |

NFR-001 由 FE-01 逐手斷言，從落子確認成功，到對手頁同時顯示該手與新回合，須在 2 秒內完成。

依規格排除對戰技能、公開配對、會員與排行榜、線上再戰與單方重開、跨裝置接管與歷史對局清單。

實作時仍須驗證排程接線、故障回滾與舊模式的完整策略。聊天請求與背景排程都可能先寫入逾時裁定，現有公開介面無法辨識實際寫入者。

請確認這份測試計劃。

### 預答

確認

### 最終產出

`specs/001-connect-four-online/testplan.md` 已依預答確認，可交給 `tasks` 拆成任務。共 69 個規劃案例，文件查核零項問題。
