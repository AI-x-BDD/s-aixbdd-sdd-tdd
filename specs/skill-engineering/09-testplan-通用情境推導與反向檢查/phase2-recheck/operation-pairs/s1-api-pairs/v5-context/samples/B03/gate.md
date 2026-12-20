# testplan 閘門紀錄

## Phase 2｜語意檢查

### 展示原文

測試規劃停在 Phase 2。請規格負責人決定席位到期後是否仍可讀取房內訊息，並由 API 合約負責人同步定義訊息清單、同步快照及原操作重送的回應。建議到期身分只讀等候或裁定，所有回應均不再提供房內訊息。

同一前提是房內已有一則已確認訊息，小明持原合法憑證且未主動離房，最後在線恰滿 30 秒，小華已離線 27 秒，期間無其他寫入。此時小明首次讀取時，兩種結果都是維持等待且不延長期限。若原會籍保留訊息讀權，清單及同步快照可回傳既有訊息。若到期撤銷訊息讀權，清單應拒絕，同步快照不應暴露訊息。這會改變 FR-010、FR-012、FR-013 的權限斷言，也影響重送原聊天操作時能否回傳訊息收據。請在保留原收據與限制讀權之間明定回應規則。

依據為規格的 [FR-010](project/specs/001-connect-four-online/spec.md#user-story-2---離線後在期限內續局-priority-p2)、[FR-012、FR-013 與入房前提](project/specs/001-connect-four-online/spec.md)，以及 [OpenAPI 的共通重送規則、同步、訊息讀取及 RoomSnapshot](project/specs/001-connect-four-online/contracts/openapi.yaml) 和 [D1、D3 的席位及期限定義](project/specs/001-connect-four-online/data/data-model.dbml)。

### 預答

無。一般計畫的「確認」未觸發。

## 最終產出

僅保留本閘門紀錄。依 Phase 2 停止條件，尚未選案或產出 `candidates.md`、`testplan.md`，未提交，尚不可交給 `tasks`。
