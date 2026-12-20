# Phase 2 步驟 5 選案｜四子棋線上雙人對戰

沿用 [candidates.md](candidates.md) 的 C01～C60。下表依入選案例標示合併、分案及證據限制。A＝小明（紅）、B＝小華（黃）、X＝小美（房外）。時間均相對各自最後確認在線。來源見 [規格](project/specs/001-connect-four-online/spec.md)、[介面盤點](project/specs/001-connect-four-online/plan.md)、[REST 合約](project/specs/001-connect-four-online/contracts/openapi.yaml)、[DBML](project/specs/001-connect-four-online/data/data-model.dbml)、[UI](project/specs/001-connect-four-online/ui/plan.md)、[研究 §3–4](project/specs/001-connect-four-online/research.md)。

| 候選 | 入選前提、操作及預期 | 入口、依據與去向 |
| --- | --- | --- |
| C01 | 空庫 A 建房、B 持回傳碼加入，兩個對應席位及同房識別 | Store registerRoom/joinRoom D01–02，B1 H01–02，F1 J01；FR-001 |
| C02–04 | 雙席滿拒 X；不存在與關閉碼拒絕；一個空席只接受一名競爭者 | B1 join H03–05；關閉碼併 H13；Store joinRoom 為交易邊界；FR-002/007/016 |
| C05–06 | 首次建房／加入回應遺失後重送得原收據；活躍身分復用同鍵但換動作、房間或輸入拒絕 | B1 H06–07；Store registerRoom/joinRoom 及受保護命令為候選，命令間收據命名空間以 HTTP 觀測；FR-016、合約 |
| C07–08 | 空白暱稱、空房碼顯示對應錯誤；房外或無憑證不得執行受保護路徑 | F1 F01；B1/B2/B3 H08、B4 H44；同名 Store 使用雜湊，HTTP 保留 Bearer 驗證；FR-016、UI §5、合約 |
| C09–11 | A 單準備不開局；雙準備只得一空局，固定來源涵蓋兩先手；同鍵重送、異鍵重按、同時準備維持唯一棋局 | Store ready D03–04，B1 H09–11、F1 J01；members/savedGame 取證；createGame 跳過準備；FR-003/016 |
| C12–13 | 已準備留守者清除準備並可補位；最後一位離開關房，重送保留收據，原碼拒絕加入 | B3 leave、B1 join H12–13、F1 F02；members 先讀，再讓新人加入；Store leave 是資料入口；FR-007/016 |
| C14 | 當前席於欄 1、7 或有棋欄合法走一步，最低空格與換手正確 | Store play D05；B2 H14、F2 J01；addMove 略過授權及回合，moves/savedGame 只讀；FR-004/005 |
| C15–19 | 非當前席、異局／錯手、滿欄、欄 0/8、等候或終局落子各遭拒，原棋步和結果維持 | B2 H15–20；Store play/Domain play 候選，HTTP 保留拒絕合約；FR-005 |
| C20–22 | 同鍵同手並行／重送只落一次；異鍵同手只接受一欄；第 7 手與對手離開依有效先後裁定 | B2/B3 H21–23；Store play/leave 與 savedGame；依序施作兩種順序並保留併行可接受集合；FR-006/008/016、SC-003 |
| C23–25 | 四方向首成線即終局；第 42 手有線和無線分開；已保存的結果經 leave、sync、評估仍不變 | B2 H24–26、F2 J01/F04；Store assessRooms D09、B3 H36；Domain snapshot 只證規則；FR-006/016 |
| C26–28 | 兩頁看到同盤／回合；新版後交付舊盤／異房較高版不污染；對手見棋與回合 ≤2 秒 | F2/B2/B3 J01、F03、F05；F03 走瀏覽器回應交付，未採無宣告的 Node 入口；FR-004、NFR-001/SC-002 |
| C29 | 同機雙人與人機可落子；線上顏色、字體與棋盤可操作 | F1/F2 F06–08；FR-017/018、UI §2 |
| C30–31 | A 過 4.999→5 秒、B 在線落子遭拒；A 於 29.999 秒返回，同房續局 | Store sync D06–07、B2/B3 H27–28、F3 J02；Domain evaluate/checkIn 僅規則；FR-009/010/011 |
| C32–34 | 原頁重整／重啟可在原期限恢復；房碼無法接管；具資格 A 在正常、暫停局離開均認輸 | B3 H29/H31、B1/B3 H30、F3 J02/F09；Store leave 交易見 D12；FR-008/011/015/016、SC-004 |
| C35–38 | 到期席、在線席分别同步；對手離線未到期先等待，其後未到期同步勝，或錯開／同時到期作廢 | Store sync D08、B3 H32–35、F3 J02；members/savedGame 先讀；FR-010、合約 |
| C39 | 無同步時主動評估 5 秒及 30 秒；前者僅規則可獨立判別，後者可首次唯讀驗證持久裁定 | Domain evaluate、Store assessRooms D09；真排程接線 H37 保留 30 秒；5 秒缺少持久房狀態唯讀入口；plan B3、FR-009/010 |
| C40 | 房交易中途失敗後應用原時間重判 | 排除執行案例。Store 宣告與環境沒有證明可控制交易中途故障位置；列風險 R4；plan B3、DBML |
| C41–44 | 以合法當前席及手數送落子。到期方在線對手勝、多角色等待、雙到期作廢；拒絕不新增棋步 | Store play D10–11、B2 H38；Store savedGame/moves/members 先讀；同步、離開、聊天、排程退出控制窗口；FR-005/009/010 |
| C45–48 | 到期席離開不認輸；在線對手離開先得逾時勝再離席；等待中合格對手離開認輸；雙到期先作廢 | Store leave D12–14、B3 H39；保留兩位發起者與不同會籍效果；Domain resign/evaluate 缺授權與提交；FR-008/010/016、合約 |
| C49–52 | 合法文字：到期席拒發、在線席逾時勝後仍可發；等待中分別拒過期席、允許具會籍的未到期離線席；雙到期拒發 | B4 H40–42；GET messages 與 Store 唯讀；沒有等價的獨立聊天命令，HTTP 不能隔離排程歸因；FR-010/012/013/016 |
| C53 | 未達期限行為作對照：在線合法落子、具資格離開、發訊及讀訊不續期 | D11/D14、H43，讀訊以 H45 核對；不得用 sync 先讀；FR-010、GET 合約 |
| C54–55 | 依序雙向發訊後重整仍同序；房外和缺憑證讀寫遭拒且無外洩 | B4 H44–45、F4/B3 J03；FR-012/013/015/016、SC-004/005 |
| C56–58 | 空白與 101 碼位拒；1/99/100 碼位接受，含補充平面；標記原樣呈現 | B4 H46–48、F4 F10–11；FR-013/014、合約、UI §5 |
| C59–60 | 同鍵聊天只寫一次、兩個獨立合法操作各寫一次並同序；終局結果與訊息跨重啟 | B4 H49–51、B3 sync；Store savedGame 可先取棋局，缺直接訊息 Store 邊界；FR-012/015/016 |
