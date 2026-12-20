# testplan 閘門紀錄

## Phase 2 語意檢查

### 展示原文

測試計畫停在語意檢查。請規格負責人確認，一席已逾期、另一席暫離且仍可重連時，後者主動離房應如何裁定。

- 固定情境為小明最後於第 0 秒確認在線，小華於第 10 秒確認在線。第 30 秒，小華使用原席位憑證送出新的離房請求。此時小明剛逾期，小華已暫離 20 秒。以離房回應後、下一次同步或定時評估前的已保存結果為準。
- [FR-010 與 Edge Cases](project/specs/001-connect-four-online/spec.md#edge-cases) 要求等待小華同步返回或到期，並明定離房不構成返回。依此讀法，棋局維持 `paused`，結果為 `in_progress`、勝方為空。[FR-008](project/specs/001-connect-four-online/spec.md#user-story-2---離線後在期限內續局-priority-p2) 與 [離房 API](project/specs/001-connect-four-online/contracts/openapi.yaml#L178) 則要求仍具資格的成員在暫停時離房即認輸。依此讀法，棋局轉為 `finished`，保存 `resignation` 並判小明獲勝。合約總則要求在回應前保存應有裁定，未交代這兩條規則的優先順序。
- 建議讓仍具資格的玩家主動離房時立即認輸，沿用離房 API 的行為。請規格負責人明訂此情境的離房是否生效、應保存的結果與勝方，再由 API 合約反映同一決定。這會決定 FR-008、FR-010、FR-016 的離房回應、席位及首次持久化斷言。

### 預答

無。[start.md](start.md) 的「確認」只適用於一般計畫展示。

## 最終產出

語意檢查待決，依 SOP 停止。未建立 `testplan.md`，未交給 `tasks`，未提交。
