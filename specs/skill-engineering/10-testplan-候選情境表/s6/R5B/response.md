測試規劃停在語意閘門。到期判定與請求處理的順序會改變必要斷言，需先由規格與 API 合約權責者確認。

**閘門 1｜規劃輸入通過**  
唯一目標為「四子棋線上雙人對戰」。規格、系統分析、技術研究、API 合約、資料模型與 UI 規劃均已讀取，目標目錄沒有既有 `testplan.md`，無須覆寫確認。[功能規格](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-s6-a4005e3r/R5B/project/specs/001-connect-four-online/spec.md)

**閘門 2｜待釐清三項決定**

1. **拒絕請求前是否必須保存到期裁定。** 小明剛滿 30 秒，小華仍在線，定時評估與同步均尚未執行。小明以原憑證落子、離開或發訊息時，請求都可回 `403 RECONNECT_EXPIRED`，但回應後首次唯讀查詢可能已讀到 `timeout`、小華獲勝，也可能仍讀到 `in_progress`，等同步或定時評估才寫入。若兩人均到期，同一決定會影響首次讀到的是 `void` 還是 `in_progress`。請明定哪些入口必須在拒絕前提交裁定。建議由系統分析與 API 合約共同列出各入口的責任及提交時點。[FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-s6-a4005e3r/R5B/project/specs/001-connect-four-online/spec.md:73) · [定時評估設計](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-s6-a4005e3r/R5B/project/specs/001-connect-four-online/plan.md:71)
2. **仍在線的玩家離開時，逾時與認輸何者優先。** 同樣是小明剛滿 30 秒且尚未裁定，改由仍在線的小華主動離開。先處理到期會保存 `timeout`、小華勝。先處理離開會保存 `resignation`、小明勝。請由產品規格明定優先順序，再由離開合約反映。建議先處理已生效的到期裁定。[FR-008～FR-010](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-s6-a4005e3r/R5B/project/specs/001-connect-four-online/spec.md:69) · [離開合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-s6-a4005e3r/R5B/project/specs/001-connect-four-online/contracts/openapi.yaml:178)
3. **到期的原席位能否讀取聊天。** 房內已有訊息，小明剛到期、未主動離房，對手仍在重連期限內。聊天 GET 以「仍有會籍」授權，同步允許到期的原身分讀取等待狀態，且快照包含 `messages`。現有文件未明定小明的 GET 應回 `200` 並帶原訊息，還是回 `403`，也未明定同步快照應否帶訊息。請由 API 合約統一兩條讀取路徑的授權。建議同步保留等待與裁定資訊，並明定到期席位在兩條路徑上的訊息可見性。[同步合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-s6-a4005e3r/R5B/project/specs/001-connect-four-online/contracts/openapi.yaml:156) · [聊天讀取合約](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-s6-a4005e3r/R5B/project/specs/001-connect-four-online/contracts/openapi.yaml:247)

一般計畫確認閘門尚未到達，預答「確認」未使用。本輪未寫入 `testplan.md` 或 `first.md`，未提交，測試計畫尚不可交給 `tasks`。