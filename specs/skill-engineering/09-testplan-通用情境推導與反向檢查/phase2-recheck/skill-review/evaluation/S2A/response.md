測試計劃停在語意檢查閘門。請規格與 API 合約負責人確認：仍在重連期限內的玩家，直接落子、離房或發訊息，是否算作確認在線並返回對局？

- **規劃輸入閘門通過。** 唯一目標為「四子棋線上雙人對戰」。規格、分析計劃、技術研究、API 合約、資料模型與 UI 計劃均已找到，目錄內無既有 `testplan.md`。[規劃目錄](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-pair-o1k8wsn2/S2A/project/specs/001-connect-four-online)
- **語意檢查閘門待決。** 固定同一局：甲已離線滿 30 秒，乙已離線 29 秒且輪到乙。期間沒有同步或排程先完成裁定。若乙直接送出的請求算作返回，系統須在回應前保存「乙逾時獲勝」。若只有 `/sync` 算作返回，乙的落子會因暫停遭拒並維持等待，乙直接離房則會依暫停中離房規則判甲獲勝。發訊息也受同一決定影響，因為它可能觸發逾時裁定。這會改變回應、勝方及首次讀回的保存結果。[FR-008～FR-011](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-pair-o1k8wsn2/S2A/project/specs/001-connect-four-online/spec.md:69) · [API 裁定與保存規則](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/tp-pair-o1k8wsn2/S2A/project/specs/001-connect-four-online/contracts/openapi.yaml:11)

建議明定只有 `/sync` 確認在線，並在合約補上上述三種請求的處理順序與應保存結果。一般計劃展示尚未到達，預答「確認」未套用。未建立 `testplan.md` 或 `first.md`，未提交，目前尚不可交給 `tasks`。