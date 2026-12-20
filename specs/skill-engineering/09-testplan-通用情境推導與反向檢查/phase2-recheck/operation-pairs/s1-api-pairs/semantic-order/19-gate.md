四子棋線上雙人對戰的測試計劃停在語意檢查。請規格與 API 合約的負責人確認，仍在重連期限內的原玩家，是否能用落子、離開或發訊息作為返回時的第一個操作，以及該操作是否必須先計入返回再裁定。

同一情境下，甲最後在第 0 秒確認在線，乙最後在第 10 秒確認在線。第 30 秒時，甲已到期，乙已暫離但仍可返回。房間已暫停且尚未裁定。乙以原憑證直接送出「離開」，期間沒有同步或其他寫入。

- 若「離開」先算乙返回，系統須先保存 `timeout`，由乙獲勝。隨後離開不改判。
- 若要先同步才算乙返回，房間仍在等待，乙仍具資格離開。系統須保存 `resignation`，由甲獲勝。

同一決定也影響乙直接落子或發訊息時，回應前應保存的棋局結果。落子的測試還需要確定應回「棋局暫停」或「已終局」。FR-010 與 US2-4 要求依對手是否返回裁定。合約要求這些操作在回應前保存應有裁定，即使操作遭拒，並明定同步可續期。資料模型也只明定同步的續期順序。請先在規格定義哪些操作構成返回，再在合約寫明裁定與命令的先後。 [spec.md](/tmp/tp-sjjtn4mn/project/specs/001-connect-four-online/spec.md:64) · [共用期限規則](/tmp/tp-sjjtn4mn/project/specs/001-connect-four-online/contracts/openapi.yaml:11) · [同步合約](/tmp/tp-sjjtn4mn/project/specs/001-connect-four-online/contracts/openapi.yaml:165) · [離開合約](/tmp/tp-sjjtn4mn/project/specs/001-connect-four-online/contracts/openapi.yaml:187) · [資料模型 D3](/tmp/tp-sjjtn4mn/project/specs/001-connect-four-online/data/data-model.dbml:117)

本次未建立 `testplan.md`，尚不可交給 `tasks`。
