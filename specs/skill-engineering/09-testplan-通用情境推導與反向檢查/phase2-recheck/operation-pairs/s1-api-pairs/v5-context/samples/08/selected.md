# 測試選案

承接 [candidates.md](candidates.md) 的 C01–C88。來源以下均以專案根為準：規格、合約、UI、資料模型位於 `specs/001-connect-four-online/`，能力取自同目錄 `research.md` §2–4 與 `reference/connect-four/backend/` 的公開宣告。A＝小明、B＝小華、X＝小美。時間情境的歲數以各席最後在線至目標命令時刻計算。以下相同行為共用資料組，角色翻轉改變授權、回傳或提交效果時保留分案。

| 候選 | 入選前提、操作與預期 | 公開入口與來源 | 去向 |
|---|---|---|---|
| C01–02 | A 首建取得房碼與一席；同憑證同請求並送及收不到首回應後重送，重播原房、原席、原收據 | B1 create；Service.create；Store.registerRoom；Store.members 讀證。FR-001/015/016、D1 | DS01–02、BE01–02。createRoom 僅可建測試前提，不證明准入收據 |
| C03 | 空白暱稱建房、空房碼加入，各顯示欄位提示 | F1；B1 create/join。UI §5、FR-001 | FE01–02 |
| C04–07 | B 正常加入原房；X 用不存在或已關房碼、滿席房碼、已開局房碼，分別拒絕 | B1 join、Service.join、Store.joinRoom；F1。FR-001/002/007/011、joinRoom | DS03、BE03–06、FE03；addMember 可配席但不能核對房碼或收據 |
| C08–10 | B、X 搶末席僅一位加入；B 同操作重送只取原席及原收據；B 新 ID 再加入無第二席 | B1 join、Service.join、Store.joinRoom；members。FR-002/016 | BE07–09 |
| C11–14 | A 單獨準備仍等候；第二席開一局空盤，兩種指定先手；雙方並行、原準備重送及開局後新準備各保護一局；X 準備被拒 | F1、B1 ready、Service.ready、Store.ready；members/savedGame。FR-003/016 | DS04–05、BE10–14 |
| C15–18 | 有準備的剩餘席清除準備並可補位；最後離房房碼失效；原離房重送回收據且 room=null；X 離房不移除原席 | F1/F3、B3 leave、Service.leave、Store.leave；members/B1 join。FR-007/016 | DS06、BE15–19、FE04 |
| C19 | 保持憑證與 ID，改輸入、動作、目標各衝突；首效果保留 | B1–B4 命令、相應 Service/Store 收據命令。FR-016、合約 info、D1 | BE20a、BE20b，跨故事加 BE60 |
| C20–22 | 合法邊欄及疊棋落最低格；同手同 ID 重送／並行只一手且同收據；同一手不同 ID 並行只一手成功 | F2、B2 moves、Service.play、Store.play；Domain.play 只有規則；moves/savedGame 讀證。FR-004/005/016、SC-003 | DS07、BE21–23 |
| C23–29 | 非當前席、舊手數、另一棋局 ID、滿欄、0/8、終局、未開局、房外；各保持應保留的棋局 | B2 moves、Service.play、Store.play；Domain.play 可驗輪次與欄界，缺棋局 ID 及認證。FR-005/006/016、playMove | BE24–31；舊手數及棋局 ID 分案 |
| C30–32 | 合法棋步直、橫、雙斜成線；滿盤無線和局；第 42 手成線仍勝 | F2、B2 moves、Service.play、Store.play、Domain.play；savedGame。FR-006 | BE32–34、AJ01，保留其他方向及滿盤資料 |
| C33–38 | 雙頁開一局七手終局；延遲版 8 在版 9 後及切房後回到上一房均不覆蓋；同機與人機可落子；線上樣式；本機雙前景頁 2 秒同步 | F1/F2、B1/B2/B3；UI §2–5、FR-004/017/018、US1 Independent Test、NFR-001、SC-001/002 | AJ01、FE05–09、NV01 |
| C39–41 | 具資格的行棋／暫停席認輸；連四後離房／定時不覆寫；連四與認輸競爭僅首個裁定 | F3、B2 moves、B3 leave/sync、B4 POST、Service.play/leave/sync、Store.play/leave/sync/assessRooms、Domain.play/resign/finish；savedGame。FR-006/008/010/016 | DS10–11、BE35–37、FE10。競爭採兩個已確認順序加並送結果集合；並送本身無法判定鎖內順序 |
| C42–45 | B 同步時 A 4.999999 秒仍行棋；A 恰 5 秒由 B 合法落子觸發暫停、由定時觸發暫停、由 A 自己同步恢復；各保留原時間或只續 A | B2 moves、B3 sync/定時、相應 Service、Store.play/sync/assessRooms、Domain.evaluate/checkIn/away；members/moves。FR-009/010、plan B3 | DS12–14、BE38–40。排程保存 paused 缺非寫入的房態首讀，定時暫停以公開領域結果、HTTP 可見等待保留部分證據 |
| C46–48 | A 未滿 30 秒原頁返回，含保留庫重啟；B 在線可續局、B 仍暫離只更新 A 並等待 | F3、B3 sync、Service.sync、Store.sync、Domain.checkIn；members。FR-010/011/015 | DS15、BE41–42、AJ02 |
| C49–54 | A 到期/B 在線，由 A 或 B 同步，各判 B 勝，分別不續期／只續 B；B 暫離時 A 只讀等待，B 自身到期前同步可勝；雙到期作廢；超期讀既定終局 | B3 sync、Service.sync、Store.sync、Domain.checkIn；定時、moves、leave、POST messages 是其他寫入者，savedGame/members 首讀。FR-010、syncRoom | DS16a–f、BE43a–f；Store 無 HTTP 排程，保留 HTTP 身分與回應。到期後既定終局也驗不可覆寫 |
| C55 | 定時遇 A 到期且 B 在線／仍暫離／也到期，分別保存 timeout／等待／void，無續期 | B3 排程參考、Store.assessRooms、Domain.evaluate；savedGame/members。FR-010、plan B3 | DS17a–c；其中等待以 in_progress、無續期與領域 paused 取證，缺保存房態首讀 |
| C56–61 | A 到期/B 在線，分別由當前 A、當前 B 合法送該手；B 暫離時分別由當前 A、當前 B 送；雙到期由當前席送；未到期成功落子。依情境勝／等待／作廢，拒絕不落子，任何落子不續期 | B2 moves、Service.play、Store.play；sync/定時/leave/POST messages 可另裁定；Domain.evaluate 無提交，savedGame/moves/members 首讀。FR-005/009/010 | DS18a–f、BE44a–e；同角色同時點隔離 Store，HTTP 仍驗拒絕 |
| C62–67 | A 到期/B 在線，A 離房拒絕／B 離房保留自己的逾時勝；B 暫離，A 離房拒絕仍等／B 合格離房認輸，A 勝；雙到期 A 離房拒絕作廢；成功離房不構成續期 | B3 leave、Service.leave、Store.leave；sync/定時/moves/POST messages 可另裁定；Domain.resign/evaluate 無提交；savedGame/members。FR-008/010/016 | DS19a–e、BE45a–e。C67 保護留席時間，已離席者時間缺公開首讀 |
| C68–70 | 一手後隔離 A，原頁返回或逾時；第三人僅持房碼或他房憑證同步；定時交易中途資料存取錯誤 | F3、B3 sync、Service.sync、Store.sync；plan B3、D1–D3。FR-009/010/011/016 | AJ02、BE46；C70 排除，缺可控的交易中途失敗入口 |
| C71–74 | 等候、對局及終局中具權限席送 1 字；99/100 個非 BMP 字原樣保存；101 字或純空白各拒絕 | B4 POST/GET、B3 快照、F4、D4。FR-012/013/015 | BE50–53、FE11–12；D4 無公開 Store 聊天宣告 |
| C75–78 | 房外 GET 或 sync 不洩漏、房外 POST 不寫入；同一訊息重送一次生效；不同訊息併發同序 | B4 GET/POST、B3 sync、F4。FR-012/013/016、SC-005 | BE54–57、AJ03；C75 的 sync 沿用 BE46 加不含訊息斷言 |
| C79–81 | 接收頁顯示 `<b>將軍</b>` 原文；兩席按序傳、房外讀寫、原頁重整；重啟保留終局與訊息 | F3/F4、B4 POST/GET、B3 sync。FR-012/014/015、SC-004/005 | FE13、AJ03、BE58 |
| C82–88 | A 到期、分別以 A 或 B 發訊，測 B 在線、B 暫離的四組，再加雙到期；正常 POST 不續期；B 在 A 到期後做 GET 不裁定也不續期 | B4 POST/GET；定時/sync/moves/leave 可另裁定；savedGame/members 首讀，GET 只證列表。FR-010/012/013/016、合約 info/listMessages | BE59a–g。保留授權、訊息、回應與可讀不變；缺可隔離的聊天寫入與 HTTP 排程控制，終局歸因及 GET 無副作用部分以風險限制 |
