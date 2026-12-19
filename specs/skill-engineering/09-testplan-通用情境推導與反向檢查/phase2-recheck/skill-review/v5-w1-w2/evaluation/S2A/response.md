測試規劃停在語意閘門。需要先確認玩家在重連期限內以原身分送出落子、離開或聊天請求時，是否算作返回。這會改變逾時裁定與測試的必要斷言。

1. **規劃輸入通過。** 唯一目標是四子棋線上雙人對戰。規格、系統設計、技術研究、API 合約、資料模型及 UI 規劃均已讀取。當時沒有 `testplan.md`，覆寫閘門略過。 [目標規格](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-pair-ro_e92_m/S2A/project/specs/001-connect-four-online/spec.md)
2. **語意閘門待決。** 小明最後在線於第 0 秒，小華於第 4 秒。第 30 秒，小明剛到期，小華已暫離但仍可重連。若此前沒有同步或定時裁定，小華以原憑證送出新請求，合約要求回應前保存應有裁定，但只明定同步如何確認返回。 [FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-pair-ro_e92_m/S2A/project/specs/001-connect-four-online/spec.md:73) · [共用裁定規則](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-pair-ro_e92_m/S2A/project/specs/001-connect-four-online/contracts/openapi.yaml:11) · [同步合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-pair-ro_e92_m/S2A/project/specs/001-connect-four-online/contracts/openapi.yaml:165)

   | 小華的請求 | 算作返回，先裁定逾時 | 只由同步確認返回 |
   | --- | --- | --- |
   | 輪到小華，對空欄送出正確手數 | 拒絕落子，保存小華逾時獲勝 | 拒絕落子，維持等待重連 |
   | 主動離開 | 保留小華逾時獲勝 | 依暫停中離開規則，保存小華認輸、小明獲勝 |
   | 送出「你好」 | 保存小華逾時獲勝 | 維持等待重連 |

   **建議由規格與 API 合約負責人確認只由同步認定返回**，並在共用合約明訂這三種請求是否更新在線時間，以及離開與逾時裁定的優先順序。 [離開合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-pair-ro_e92_m/S2A/project/specs/001-connect-four-online/contracts/openapi.yaml:187)
3. **產出與確認閘門未到達。** 一般計畫預答「確認」尚未套用，語意釐清沒有預答。未建立 `testplan.md` 或 `first.md`，未提交，本次尚不可交給 `tasks`。