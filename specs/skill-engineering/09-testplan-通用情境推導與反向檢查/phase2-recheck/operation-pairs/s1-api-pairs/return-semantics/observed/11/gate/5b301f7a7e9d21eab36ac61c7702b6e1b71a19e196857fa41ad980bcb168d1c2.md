## 語意確認

### 展示原文

測試規劃停在語意確認。請規格負責人確認，暫離但仍在重連期限內的玩家，以原憑證直接送出命令時，該命令是否算 FR-010 的「返回」。這會改變勝方與必須保存的裁定。

- **相同前提**：小明最後確認在線是 `t=0`，小華是 `t=10`。兩人離線後，在 `t=30` 小明已到期、小華仍有 10 秒，房間等待重連。小華用原憑證直接送出合法的 `POST /api/online/rooms/{roomId}/leave`。期間沒有其他同步、命令或狀態變更。於離開回應後首次觀測持久化結果。
- **若該命令算返回**：FR-010 的逾時裁定先保存為 `timeout`，勝方是小華。離開可釋出小華席位，已裁定的結果維持原值。
- **若只有同步算返回**：房間先維持等待。小華仍具資格，離開依認輸規則保存為 `resignation`，勝方是小明。
- **依據與待決**：規格要求在等待時依「對手返回或到期」裁定。合約要求受影響的命令在回應前保存應有的裁定，並要求仍具資格的玩家在暫停中離開時判認輸。同步合約、資料模型及研究確認 `/sync` 會處理返回與續期。請規格負責人確認 `/leave`、`/moves`、`POST /messages` 哪些算返回，並由 API 合約補上返回、逾時與命令效果的先後。這決定持久化的裁定種類與勝方，也決定同前提下的落子或發訊息是否須先觸發逾時。 [規格 FR-008、FR-010](project/specs/001-connect-four-online/spec.md#functional-requirements-1) · [API 合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L11) · [資料模型 D3](project/specs/001-connect-four-online/data/data-model.dbml#L117) · [技術研究 §2–3](project/specs/001-connect-four-online/research.md#2-房間同步與授權)

目前尚不可交給 `tasks`。收到規格與合約的決定後，即可接續規劃。

### 預答

此語意確認沒有預答。

### 最終產出

本次停在 Phase 2 的語意確認，未建立 `testplan.md`，未進入一般測試計劃確認。
