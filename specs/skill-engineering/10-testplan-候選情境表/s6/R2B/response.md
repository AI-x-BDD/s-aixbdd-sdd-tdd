本次停在 `testplan` 的 Phase 2 語意閘門。規格已定義 5 秒暫停與 30 秒裁定，但有幾種請求先於同步或排程抵達時，現有合約無法決定回應後第一次讀取應看到什麼。未建立 `testplan.md` 或 `first.md`，未提交，目前不可交給 `tasks`。

**Phase 1 通過。** 唯一目標是「四子棋線上雙人對戰」。規格、系統分析和技術研究齊備，目錄中沒有既有測試計畫，略過覆寫閘門。 [spec.md](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-s6-a4005e3r/R2B/project/specs/001-connect-four-online/spec.md) · [plan.md](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-s6-a4005e3r/R2B/project/specs/001-connect-four-online/plan.md) · [research.md](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-s6-a4005e3r/R2B/project/specs/001-connect-four-online/research.md)

**Phase 2 待釐清。** 下表保留合併前的未定情境。各列使用原席位憑證與新操作識別，輸入符合格式。時間門檻剛生效，且同步與排程尚未處理。首讀指收到回應後、任何其他操作介入前的觀測。 [FR-008～FR-011](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-s6-a4005e3r/R2B/project/specs/001-connect-four-online/spec.md:69) · [Rule 5](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-s6-a4005e3r/R2B/project/.agents/skills/testplan/rules/測試計劃-格式規範.md:291)

| 操作者 | 對方狀態 | 時間點 | 操作 | 未定的首讀結果 | 觀測時機 | 需求依據 | 待釐清問題 |
|---|---|---|---|---|---|---|---|
| 在線且輪到的玩家 | 剛暫離 | 對方滿 5 秒 | 送正確手數、落空欄 | 均拒絕且不增棋步。暫停已提交，或尚待評估提交 | 拒絕後首讀 | FR-005、FR-009；B2、B3 | 這次拒絕是否須先提交暫停？ |
| 在線且輪到的玩家 | 剛到期 | 對方滿 30 秒 | 送正確手數、落空欄 | 均拒絕且不增棋步。已保存操作者逾時獲勝，或尚未保存裁定 | 拒絕後首讀 | FR-005、FR-010；B2、B3 | 這次拒絕是否須先提交逾時勝負？ |
| 剛到期且原本輪到的玩家 | 在線 | 本人滿 30 秒 | 以原身分送正確手數、落空欄 | 均拒絕且不續期。已保存對手逾時獲勝，或尚未保存裁定 | 拒絕後首讀 | FR-005、FR-010；B2、B3 | 到期者的落子遭拒時，是否須先提交逾時勝負？ |
| 已到期且原本輪到的玩家 | 剛到期 | 第二席滿 30 秒 | 以原身分送正確手數、落空欄 | 均拒絕且不續期。已保存作廢，或尚未保存裁定 | 拒絕後首讀 | FR-005、FR-010；B2、B3 | 到期者的落子遭拒時，是否須先提交作廢？ |
| 在線且仍有操作資格的玩家 | 剛到期 | 對方滿 30 秒 | 主動離開 | 先裁定操作者逾時獲勝再離房，或先受理離房為認輸、由對方獲勝 | 離房回應及首讀 | FR-008、FR-010；B3 | 離房是第一個請求時，逾時與認輸何者優先？ |
| 剛到期的玩家 | 在線 | 本人滿 30 秒 | 以原身分主動離開 | 均拒絕、無認輸且不續期。已保存對手逾時獲勝，或尚未保存裁定 | 拒絕後首讀 | FR-008、FR-010；B3 | 到期者的離房遭拒時，是否須先提交逾時勝負？ |
| 已到期的玩家 | 剛到期 | 第二席滿 30 秒 | 以原身分主動離開 | 均拒絕、無認輸且不續期。已保存作廢，或尚未保存裁定 | 拒絕後首讀 | FR-008、FR-010；B3 | 到期者的離房遭拒時，是否須先提交作廢？ |
| 在線玩家 | 剛到期 | 對方滿 30 秒 | 發送「你好」 | 均新增一則訊息。成功快照已帶逾時勝負，或仍未裁定 | 發訊回應及首讀 | FR-010、FR-012；B3、B4 | 合法發訊是否須先評估並提交逾時勝負？ |
| 剛到期的玩家 | 在線 | 本人滿 30 秒 | 以原身分發送「你好」 | 均拒絕且不新增訊息。已保存對手逾時獲勝，或尚未保存裁定 | 拒絕後首讀 | FR-010、FR-013；B3、B4 | 到期者的發訊遭拒時，是否須先提交逾時勝負？ |
| 已到期的玩家 | 剛到期 | 第二席滿 30 秒 | 以原身分發送「你好」 | 均拒絕且不新增訊息。已保存作廢，或尚未保存裁定 | 拒絕後首讀 | FR-010、FR-013；B3、B4 | 到期者的發訊遭拒時，是否須先提交作廢？ |
| 到期且未主動離房的原玩家 | 仍在自己的期限內 | 本人滿 30 秒 | 讀取已有訊息的聊天室 | `200` 並讀到原清單，或 `403` 且無訊息 | `GET` 回應 | FR-010、FR-013；B3、B4、D1 | 到期是否終止聊天讀權？答案也須適用於同步快照中的 `messages`。 |

[落子合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-s6-a4005e3r/R2B/project/specs/001-connect-four-online/contracts/openapi.yaml:119) · [同步與離房合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-s6-a4005e3r/R2B/project/specs/001-connect-four-online/contracts/openapi.yaml:156) · [聊天合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-s6-a4005e3r/R2B/project/specs/001-connect-four-online/contracts/openapi.yaml:210)

請規格與 API 合約負責人確認三項決定。**建議**讓房內寫入請求在回應前提交已生效的暫停或裁定，包含操作本身遭拒的請求。離房與逾時交會時，建議先依原在線紀錄裁定，已裁定後再處理離房。聊天讀權則建議明定到期即停止，並同步更新 `GET` 和同步快照的合約。

技術研究已指出 `savedGame` 可唯讀核對已保存的終局，但其回傳沒有房間暫停狀態。規則確認後，仍須核對純暫停狀態的唯讀觀測與排程隔離能力，才能判定是哪個請求提交了結果。 [research.md §3](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-s6-a4005e3r/R2B/project/specs/001-connect-four-online/research.md:29)

**預答與產出。** `start.md` 的「確認」只適用於一般計畫展示。本次未到 Phase 3 產出或 Phase 4 展示，尚無預答可套用。