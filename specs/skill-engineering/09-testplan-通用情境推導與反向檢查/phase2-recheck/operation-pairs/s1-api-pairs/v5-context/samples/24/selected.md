# Phase 2 步驟 5｜入選情境

沿用 [candidates.md](candidates.md) 的 C01–C80。下列編號也是草稿的案例索引。A＝小明，B＝小華，X＝小美。HTTP 短名均指 [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) 的 `/api/online/rooms` 路由。Store、Service 和領域入口的證據見 [研究 §3–4](project/specs/001-connect-four-online/research.md)。產品依據見 [規格](project/specs/001-connect-four-online/spec.md)。

- C01、C02｜空環境 A 建房，取得房碼及原席；同請求遺失後重送仍是原收據及 HTTP 狀態。C01 合入 AJ1，C02 留 HTTP；Store.registerRoom 可測資料效果，createRoom 只建前置。FR-001、015、016。
- C03–C07｜A 已建房：B 用真房碼加入同房異席（C03 合入 AJ1）；X 進滿房、用不存在或已關碼分別拒絕（C04、C05）；兩人爭一席與同請求並送分案，分別只一人成功與同席同收據（C06、C07）。HTTP join／Service.join／Store.joinRoom；addMember 只建前置，members 只讀。FR-001、002、007、016。
- C08、C09｜先有成功操作，保持操作者而改原鍵的輸入、動作或目標 → 衝突；新身分以真碼加入進行、暫停或終局 → 拒絕且原席保留。HTTP 命令含 join；C08 跨房並送留 C78，C09 同一拒絕參數化。FR-011、016、資料 D1。
- C10–C13｜雙席等候，第一人準備無局；第二人準備或雙席並送只開一局；同操作重送與後續新操作保持同局，房外人準備無效果。C10／C11 由 Store.ready 與 HTTP 分層，C12 按原收據／同局分支，C13 留 HTTP；createGame 只建前置。FR-003、016。
- C14–C22、C24｜合法落子驗重力和換手（C14）；錯人、遊戲／手數不符、滿欄、越界、終局、房外、未開局各留拒絕案例；同操作並送或遺失重送依 C21 參數化；不同鍵競爭分 C22。HTTP moves、Service.play、Store.play；領域 play 用於棋規，addMove 只建前置，moves／savedGame 首讀。FR-004～006、016、SC-003、合約。
- C23｜終局手重送併 C21 的終局資料；合法終局手與對手離開保留兩種已完成順序於 C23，首讀各自裁定，並送只能驗唯一裁定，不指定贏的操作。moves／leave、對應 Service／Store、savedGame。FR-006、008、016。
- C25–C29｜合法欄序列的直、橫、兩斜、滿盤和局、滿盤連四優先。領域 play／snapshot 驗算，C25 另併 AJ1 驗雙頁顯示與鎖盤。FR-006、SC-001。
- C30–C32｜C30 真雙頁落子後視圖一致併 AJ1；C31 同房舊版及舊房晚到共用前端協調案例；C32 真雙頁單次確認到對手可見 ≤2000 ms，用獨立 TDD Slice。F2、B3，HTTP sync／有 room 的命令快照。FR-004、NFR-001、SC-002、UI §3.4、§5。
- C33–C35｜等候房部分離席清準備且可補、最後離席使舊碼無效、離席重播不移除補位者。HTTP leave／join、對應 Service／Store；members 先讀。FR-007、016。
- C36–C38｜進行或兩席仍有資格的暫停局中 A 離席判 B 勝（同效果參數化），已有裁定離席只釋位，房外離席不改狀態。HTTP leave、Service.leave、Store.leave，savedGame／members 首讀；領域 resign 只驗領域。FR-008、016。
- C39–C45｜4.999 秒可走，5.000 秒仍在線者落子拒絕，29.999 秒 A 同步恢復；暫離者的落子、離席、發訊息各保留原角色與不同觀測；原頁重整／重啟讀回左下棋步與席位；房碼代憑證、已離席舊憑證各自拒絕。C41／C44 重連畫面併 AJ2 的回來分支。HTTP moves／leave／sync／messages 與已知 Service／Store 對應操作；members／savedGame 唯讀。FR-008～012、015、016、SC-004。
- C46–C51｜A 到期時，B 在線／暫離未到期／也到期導致勝、等待、作廢；有資格的 B 在等待時返回即勝，只有同步可更新未到期席，終局不可覆寫。保留 C46–C50 的同步角色、同時／先後界線與終局重讀，C49 作廢顯示同時入 AJ2 的不返回分支。C51 單獨直接 assessRooms 驗無玩家命令的效果，C80 接重啟；同步路徑另保留 HTTP。FR-010、015、plan B3、合約 sync。
- C52–C55｜有效原憑證、正確物件及回合、合法欄：A 到期而 B 在線，A／B 各在自己的原回合操作，分別拒絕逾期／已終局並存 B 勝；B 暫離時分開 A／B，分別拒絕逾期／暫停並保留等待；皆到期只存作廢。HTTP moves 驗傳輸及錯誤；Store.play 無 HTTP 背景程序時驗提交及未續期，Service.play 具 Bearer 參數但接線與隔離無證據；savedGame／members 先讀，sync／assessRooms 不作首讀。FR-005、010、016、合約 info。
- C56–C60｜A 到期且 B 在線，A 離席遭拒且存 B 勝，B 離席則先存 B 勝再釋其席；B 暫離時，A 遭拒保留等待，B 有資格離席判 B 認輸；兩席均到期原身分離席遭拒且存作廢。HTTP leave 與 Store.leave 分層；Service.leave 有宣告，savedGame／members 首讀。FR-008、010、016、合約 info／leave。
- C61–C65｜A 到期、B 在線時，A 發訊拒絕且終局應存，B 發訊成功且終局應存；B 暫離時 A 拒絕、B 接受且不返回；兩人均到期發訊拒絕且應存作廢。只確認 HTTP POST messages 寫入候選；以 savedGame／members／GET messages 首讀，暫未證明排程無代寫。FR-010、012、016、合約 info／messages。
- C66–C73｜等候／對局／終局訊息順序入 C66；重整併 AJ3，重啟另留 C67；房外讀、寫、同步分案；空白、101 碼位分案；1／99／100 碼位共用接受案例；字面標記併 AJ3；同操作重送 C72，兩席獨立並送 C73。F4、HTTP POST／GET messages、sync；資料層用 savedGame 觀察棋局，未見公開訊息 Store。FR-012～016、SC-004、005。
- C74–C76｜同機紅黃輪替、人機應手及輸入鎖定、線上配色／字體各保留 F1／F2。FR-017、018、UI §2、§4。
- C77｜同房成功路徑在提交前的連線失敗保留 Store 回滾案例；以公開 Connections 的可控失敗和 savedGame／moves／members 首讀，資料可恢復後同鍵重試。聊天及中途 HTTP 斷線只有候選，無等價資料層入口。D1～D3、plan B3、研究 §3。
- C78｜同一原身分在兩房合法執行而共用操作鍵，不同目標並送，恰一交易保存；以 HTTP moves 及兩房 savedGame／moves 取證。FR-016、資料 D1。
- C79｜舊成功落子收據在 30 秒後重播，保持原收據與盤；若此時應裁定 B 勝，回應前保存。留 HTTP 整合與 Store.play 隔離資料效果，savedGame／members 首讀。FR-010、016、合約 info。
- C80｜無人呼叫直接評估並保存終局後，對同庫啟動 HTTP，先 savedGame 再用原身分同步，兩次同盤同裁定。Store.assessRooms／savedGame、HTTP sync。FR-010、015、plan B3。
