## 閘門展示原文

測試計畫停在語意確認。尚未建立 `testplan.md`，目前不可交給 `tasks`。請規格與 API 合約負責人確認三項行為。

- **拒絕請求後何時保存逾時裁定。** 小明剛滿 30 秒未上線，小華仍在線且輪到他。同步與排程尚未處理，小華提交合法欄位。落子應拒絕、棋步應維持原樣，但拒絕回應後第一次唯讀查詢可能已讀到小華逾時獲勝，也可能仍讀到進行中，等同步或排程才保存。請確認落子拒絕是否必須一併提交裁定，以及已逾期者的準備、落子、離房與發訊息是否適用同一規則。建議明定拒絕回應前是否完成保存。 [FR-005](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-2m_cj5q9/project/specs/001-connect-four-online/spec.md:42) · [FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-2m_cj5q9/project/specs/001-connect-four-online/spec.md:73) · [落子與同步合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-2m_cj5q9/project/specs/001-connect-four-online/contracts/openapi.yaml:119) · [定時評估](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-2m_cj5q9/project/specs/001-connect-four-online/plan.md:71)
- **離房與逾時何者優先。** 同樣在小明剛到期、小華仍在線且裁定尚未保存時，小華主動離房。先處理離房會判小華認輸、小明獲勝。先處理逾時會判小華獲勝，離房只釋出席位。請明定首次離房收據與保存結果應採哪一種裁定。建議先處理已生效的逾時。 [FR-008、FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-2m_cj5q9/project/specs/001-connect-four-online/spec.md:71) · [離房合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-2m_cj5q9/project/specs/001-connect-four-online/contracts/openapi.yaml:178)
- **逾期原席位能否讀取聊天。** 小明剛到期但未主動離房，持原憑證讀取已有訊息的房間。同步合約將讀取範圍限於等待狀態或裁定，聊天合約則按會籍授權。需要確認聊天讀取應回 `200` 與原訊息，還是回 `403`，以及同步回應的 `messages` 是否須為空。建議在兩個端點明列相同的逾期讀取權限。 [同步合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-2m_cj5q9/project/specs/001-connect-four-online/contracts/openapi.yaml:156) · [聊天讀取合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-2m_cj5q9/project/specs/001-connect-four-online/contracts/openapi.yaml:247) · [原席位與期限](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-2m_cj5q9/project/specs/001-connect-four-online/data/data-model.dbml:117)

## 預答

無。

## 結果

待決。依 testplan SOP Phase 2 停止，未建立正式測試計畫，未進入一般確認閘門。
