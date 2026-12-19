測試規劃已停在 Phase 2 語意閘門，需功能擁有者確認下列行為。尚未產生 `testplan.md` 或 `first.md`，目前不可交給 `tasks`。

**閘門 1 通過。** 唯一目標為 `006-connect-four-online-pvp`，規格、系統分析、技術研究及介面資料均已讀取，目標目錄原先沒有 `testplan.md`。 [功能規格](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-006-9qvsd46r/project/specs/006-connect-four-online-pvp/spec.md) · [系統分析](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-006-9qvsd46r/project/specs/006-connect-four-online-pvp/plan.md)

**閘門 2 待決。** 已沿用 `start.md` 核准的決定。以下各列使用原席憑證、全新的操作識別碼及合法輸入。再次準備的玩家已準備過，棋局已開局。到期列均指期限剛滿且尚未裁定時的第一個請求。觀測時點是目標回應及任何同步或排程介入前的首次唯讀。 [已核准決定](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-006-9qvsd46r/start.md:2) · [FR-009～011](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-006-9qvsd46r/project/specs/006-connect-four-online-pvp/spec.md:66) · [準備合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-006-9qvsd46r/project/specs/006-connect-four-online-pvp/contracts/openapi.yaml:110) · [發訊合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-006-9qvsd46r/project/specs/006-connect-four-online-pvp/contracts/openapi.yaml:189)

| 操作者 | 對手狀態 | 操作 | 待確認的回應及保存結果 |
| --- | --- | --- | --- |
| 暫離未到期 | 在線 | 發送「好棋」 | 是否先更新在線時間並恢復原局，再保存訊息？若發訊可成功但不算返回，首讀仍會是暫停。 |
| 暫離未到期 | 在線 | 再次準備 | 是否先更新在線時間並恢復原局，再回傳原局？若準備不算返回，首讀仍會是暫停。 |
| 暫離未到期 | 暫離未到期 | 發送「好棋」 | 棋局仍暫停時，發訊是否恢復操作者的在線狀態並更新其期限？ |
| 暫離未到期 | 暫離未到期 | 再次準備 | 棋局仍暫停時，再次準備是否恢復操作者的在線狀態並更新其期限？ |
| 暫離未到期 | 剛到期 | 發送「好棋」 | 是否先計入返回，在成功回應前保存操作者逾時獲勝與訊息？若發訊不算返回，棋局應繼續等待。 |
| 暫離未到期 | 剛到期 | 再次準備 | 是否先計入返回，在回應前保存操作者逾時獲勝並回傳原局？若準備不算返回，棋局應繼續等待。 |
| 在線 | 剛到期 | 再次準備 | 是否先保存操作者逾時獲勝，再成功回傳原局？若裁定後應拒絕再次準備，需確認拒絕回應前的保存義務。 |
| 剛到期 | 暫離未到期 | 發送「好棋」 | 是否拒絕新增訊息，並在回應前保存等待對手返回或到期的狀態？ |
| 剛到期 | 暫離未到期 | 再次準備 | 是否拒絕準備請求，並在回應前保存等待對手返回或到期的狀態？ |
| 剛到期 | 同時到期 | 發送「好棋」 | 是否拒絕新增訊息，並在回應前保存作廢且無勝方？ |
| 剛到期 | 同時到期 | 再次準備 | 是否拒絕準備請求，並在回應前保存作廢且無勝方？ |

建議擁有者確認三項共用規則。期限內的發訊與再次準備沿用落子、離房的返回資格。在線玩家再次準備時，先保存到期裁定，再成功回傳原局。已到期玩家的發訊與再次準備一律拒絕，並在回應前保存依對手狀態應有的結果。

一般計畫展示的預答「確認」尚未使用，本次語意閘門沒有預答。首讀時點另有驗證缺口，因為 `POST /sync` 本身能裁定，排程也能寫入。後續須確認有不改寫狀態的公開觀測，以及能隔離排程或證明寫入順序的方式，才能驗證保存確實發生在回應前。 [同步合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-006-9qvsd46r/project/specs/006-connect-four-online-pvp/contracts/openapi.yaml:83) · [斷線與排程設計](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-006-9qvsd46r/project/specs/006-connect-four-online-pvp/research.md:42)