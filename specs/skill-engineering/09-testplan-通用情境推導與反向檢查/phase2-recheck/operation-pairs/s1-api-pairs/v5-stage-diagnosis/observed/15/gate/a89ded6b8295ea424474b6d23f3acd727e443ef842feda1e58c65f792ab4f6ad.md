# testplan 閘門紀錄

## Phase 1｜規劃輸入

`specs/001-connect-four-online/spec.md` 是唯一符合的規格。已讀取同目錄的 plan、techstack、research、contracts、data 與 UI 規劃。沒有 notification plan，也沒有既有 testplan，故沒有覆寫確認要求。

## Phase 2｜語意與測試規劃

- 重連期限、操作回應前保存與拒絕副作用已由 FR-010 及 REST 合約共同規範。保存歸因的控制限制已列入風險，未觸發待決閘門。
- 依序完成 `candidates.md`、`draft.md`、`review.md`、`checked.md`。前四份在專案根之外，與執行指示同層。

## Phase 3｜格式查核

工具標準輸出：

```json
{
  "findings": []
}
```

工具退出狀態為 0。

## Phase 4｜確認展示原文

請確認測試計劃 `specs/001-connect-four-online/testplan.md`。

開發順序為 US1 建房到終局 → US2 離線與續局 → US3 房內聊天。US2 使用 US1 的已確認棋局。US3 使用同一房間、棋局與已驗證的原身分恢復流程。

| User Story | Acceptance Journey | TDD Slice | NFR 驗證 |
| --- | ---: | ---: | ---: |
| US1 建房到終局 | 1 | 33 | 0 |
| US2 離線與續局 | 1 | 40 | 0 |
| US3 房內聊天 | 1 | 18 | 0 |

NFR-001 由 FE-06 直接斷言。在本機兩個前景頁、連線正常且沒有額外網路延遲時，對手在落子成功後 2 秒內看到新棋步及回合。

依規格範圍排除對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史清單。

隔離 Store 案例可以觀察期限裁定的持久化。HTTP 和背景排程共存時，缺少足以證明是特定 HTTP 請求首先寫下裁定的控制或證據。聊天沒有已確認的等價 Store 入口，保留 HTTP 權限、內容及可觀察的狀態檢查。雙方均到期時，缺少具資格的第三個訊息首讀者。資料庫失敗切點及排程實際執行先後也尚待驗證。

`check_testplan.py` 退出狀態為 0，`findings` 為空。結果是格式查核，測試案例待實作。

### 預答

確認

### 最終回報

`specs/001-connect-four-online/testplan.md` 已確認，可交給 `tasks` 拆成任務。這次只產出測試計劃，沒有提交或實作測試。
