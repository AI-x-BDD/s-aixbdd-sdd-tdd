# 語意確認閘門

## 展示原文

測試計畫停在語意確認閘門。請規格與 API 合約維護者確認兩項會改變必要斷言的規則。

共同前提是小華恰滿 30 秒未確認在線，小明仍在線且輪到他。棋局已暫停，尚未裁定。同一時點分別提交以下請求，並在下一次同步或定時評估前唯讀查驗已保存的結果。

1. **落子被拒後何時保存逾時結果？** 小明用正確棋局識別提交舊手數。棋步應被拒絕，盤面與手數維持原值。FR-005 和落子合約要求拒絕時保留結果，FR-010 要求到期時由在線對手獲勝。首次讀回可能是 `in_progress`，也可能已是 `timeout`、小明勝。建議明定落子交易是否須提交逾時裁定，以及拒絕時保留結果的規則如何適用。 [FR-005](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-dmtal4i8/project/specs/001-connect-four-online/spec.md:42) · [FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-dmtal4i8/project/specs/001-connect-four-online/spec.md:73) · [落子合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-dmtal4i8/project/specs/001-connect-four-online/contracts/openapi.yaml:127) · [定時評估](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-dmtal4i8/project/specs/001-connect-four-online/plan.md:71)
2. **仍有資格的玩家此時離房，誰獲勝？** 小明用原憑證提交新的離房請求。若先依 FR-010 處理到期，小明以 `timeout` 獲勝，離房不改判。若先按離房合約處理尚未裁定的暫停棋局，小華因小明認輸而以 `resignation` 獲勝。建議明定先處理已到期的裁定，並在離房合約寫明離房回應及保存結果。 [FR-008 至 FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-dmtal4i8/project/specs/001-connect-four-online/spec.md:71) · [離房合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-dmtal4i8/project/specs/001-connect-four-online/contracts/openapi.yaml:186)

本次未產出 `testplan.md`，尚不可交給 `tasks`。規格與合約補齊後，重新核對這兩個情境即可接續。 [閘門紀錄](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trans-dmtal4i8/gate.md)

## 預答

無。

## 結果

待規格與 API 合約補齊。依 SOP Phase 2 停止，未產出正式測試計畫，尚不可交給 `tasks`。
