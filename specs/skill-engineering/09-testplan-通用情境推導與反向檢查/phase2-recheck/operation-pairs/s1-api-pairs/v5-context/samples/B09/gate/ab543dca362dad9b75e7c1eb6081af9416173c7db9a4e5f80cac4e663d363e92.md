# testplan 閘門紀錄

## Phase 2｜業務語意待決

### 展示原文

測試計畫停在 US2 的離房裁定。請確認仍可重連的一方主動離房時，能否結束逾時等待。

固定同一盤未終局的暫停棋局。小明距最後同步剛滿 30 秒，小華已離線 10 秒。小華以原憑證直接送出離房請求。期間沒有同步、其他寫入或定時評估。離房回應後，首次以唯讀方式查棋局結果。

- FR-008 與離房端點規定仍具資格的暫停玩家離房即認輸。應持久保存 `resignation`，勝方為小明。依據為 `specs/001-connect-four-online/spec.md` 第 71 行及 `specs/001-connect-four-online/contracts/openapi.yaml` 第 187 行。
- FR-010 與合約總則要求在小華返回或到期前維持等待，且離房不算返回。依此讀法，首次查詢仍為 `in_progress`，勝方為空。依據為 `specs/001-connect-four-online/spec.md` 第 73 行及 `specs/001-connect-four-online/contracts/openapi.yaml` 第 11 行。

建議採用離房端點的明文，將此情境裁為小華認輸。請產品規格負責人確認離房是否能提前結束等待，並在 FR-010 與離房合約同步寫明離房是否生效，以及回應前須保存的結果與勝方。

### 預答

無。一般計畫展示的預答「確認」未適用於此待決事項。

### 最終產出

依 `.agents/skills/testplan/SKILL.md` Phase 2 第 3–4 步停止。僅產出本紀錄，未進入候選情境、計畫產出或計畫確認，尚不可交給 `tasks`。
