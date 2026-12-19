測試規劃停在 Phase 2。規格負責人需先確認逾時裁定的優先順序，以及哪些操作必須在回應前保存裁定。

1. **逾時與認輸誰先裁定。** A 剛達 30 秒、B 仍在線，房間仍記為暫停。此時 B 先送出離房請求。FR-010 要求判 B 逾時獲勝，離房合約則規定仍有資格的玩家在暫停中離房時判對手獲勝。建議先依期限判 B 獲勝，再處理離房，並在離房合約寫明優先順序。 [FR-008～FR-010](project/specs/001-connect-four-online/spec.md:71) · [離房合約](project/specs/001-connect-four-online/contracts/openapi.yaml:186)
2. **拒絕請求時是否也要保存逾時裁定。** 同一前提下，若先收到已到期 A 的落子、離房或發訊息，這些操作都應遭拒，A 的期限也不能延長。仍待確認的是，拒絕回應後首次唯讀查詢應讀到 B 已獲勝，還是仍可讀到未裁定，直到同步或定時評估執行。建議在各受影響的端點合約明訂負責保存裁定的操作與時點。 [FR-010](project/specs/001-connect-four-online/spec.md:73) · [端點合約](project/specs/001-connect-four-online/contracts/openapi.yaml:139) · [同步與定時評估](project/specs/001-connect-four-online/plan.md:71)

Phase 1 已確認唯一目標是 `001-connect-four-online`，且規劃輸入齊備，無覆寫閘門。Phase 2 的釐清沒有預答，因此一般計畫展示與預答「確認」均未觸發。未產生 `testplan.md` 或 `first.md`，未提交，目前不可交給 `tasks`。 [專案 testplan 流程](project/.agents/skills/testplan/SKILL.md)