# Phase 2 步驟 5 選案結果

依 [原候選](candidates.md) C01～C60、[規格](project/specs/001-connect-four-online/spec.md)、[規劃](project/specs/001-connect-four-online/plan.md)、[HTTP 合約](project/specs/001-connect-four-online/contracts/openapi.yaml)、[資料模型](project/specs/001-connect-four-online/data/data-model.dbml)、[UI](project/specs/001-connect-four-online/ui/plan.md) 及 [能力證據](project/specs/001-connect-four-online/research.md) 選案。HTTP 與畫面為待建入口。Store 公開方法有參考宣告，實際交易待實作；具唯讀證據的是 members、moves、savedGame。以甲／乙／丙表示小明／小華／小美。下表 HTTP 縮寫沿用 B1～B4（實際路徑見合約）。D／H／J／F 分別為資料層、HTTP、旅程與前端案例；L／T 為同類案例的群組名稱。三種到期前提使用獨立棋局，基準甲於 0 秒最後同步：A 乙於 29 秒在線、B 乙於 21 秒同步現已離線、C 兩人最後在線皆為 0 秒；在 30 秒送出目標操作。

| 候選 | 入選前提、操作與預期 | 入口與來源 | 去向 |
|---|---|---|---|
| C01 | 空庫，甲建房、乙持回傳碼加入；同房兩席 | F1、B1 create/join、Store registerRoom/joinRoom；FR-001 | D01–02、H01–02、J01 |
| C02 | 雙席等候，丙加入；房滿 | B1 join、F1；FR-002 | H03 |
| C03 | 丙分別持未分配碼、已閉房碼加入；無效 | B1 join；FR-002/007 | H04、H13，分開前提 |
| C04 | 甲獨席，乙丙競爭；只添一席 | B1 join、Store members；FR-002/016 | H05 |
| C05 | 建房、加入各丟首次回應再重送；原席原收據 | B1 create/join；FR-016、合約 | H06a–b |
| C06 | 原憑證跟同 ID 改動作／目標／輸入；拒絕且無新效果 | B1/B2/B3/B4 有收據命令；FR-016、合約 | H07a–c、T06；涵蓋跨動作、跨房與有效欄位異值 |
| C07 | 線上表單輸入空白暱稱或空房碼；對應提示 | F1；UI §5 | F01a–b |
| C08 | 無憑證或丙憑證送身分受保護操作；拒絕且無快照 | B1 ready、B2 moves、B3 sync/leave、B4 GET/POST；FR-016 | H08、T02；各入口分資料列 |
| C09 | 等候雙席，甲準備；未開局 | B1 ready、Store ready/members/savedGame；FR-003 | H09 |
| C10 | 雙方準備，雙首手樣本；同一空盤同先手 | Store ready、B1 ready、F1；FR-003 | D03、H10、J01 |
| C11 | 雙方同時準備、原 ID 重送、重按新 ID；一局 | B1 ready、Store savedGame；FR-003/016 | H11a–c |
| C12 | 甲準備、乙離開；清準備、釋位後丙補入 | B3 leave、Store members、B1 join；FR-007 | H12a–b |
| C13 | 甲獨席離開並重送；原收據、原碼失效 | B3 leave、B1 join；FR-007/016 | H13、H14，拒絕與收據分案 |
| C14 | 先手合法走欄 1 或 7（含疊子）；落最低格並換手 | B2 moves、Store play；FR-004/005 | D04、H15 |
| C15 | 非當前席送當手；拒絕 | B2 moves、Store savedGame；FR-005 | H16 |
| C16 | 當前席送錯局／舊手／未來手；拒絕 | B2 moves、Store savedGame；FR-005 | H17a–b |
| C17 | 連下同欄；第六顆成功、第七顆拒絕 | B2 moves、Store savedGame；FR-005 | H18a–b |
| C18 | 當前席送欄 0 或 8；拒絕 | B2 moves、Store savedGame；FR-005 | H19 |
| C19 | 等候或終局送落子；拒絕 | B2 moves、Store savedGame；FR-005 | H20a–b |
| C20 | 同手同 ID 競送或掉回應再送；單手單收據 | B2 moves、Store savedGame；FR-016/SC-003 | H21 |
| C21 | 同手異 ID 競送兩欄；只有一手確認 | B2 moves、Store savedGame；FR-005/016 | H22 |
| C22 | 甲第七手連四和乙離開；保留先完成的裁定 | B2 moves、B3 leave、Store savedGame；FR-006/008/016 | H25，兩種受控順序及競送不變量；競送本身無法定序 |
| C23 | 可達四向棋盤送成線手；成線者勝 | B2 moves、F2；FR-006 | H23、J01 |
| C24 | 41 手無連四，末手不成線／成線；和局／勝 | B2 moves；FR-006 | H24a–b |
| C25 | 終局後離開、同步、定時處理；終局維持 | B3 leave/sync、Store assessRooms/savedGame；FR-016 | H26a–b、D22 |
| C26 | 雙頁下完有效手；盤、手數、回合一致，僅當前席可下 | F2、B2 moves、B3 sync；FR-004 | J01 |
| C27 | 畫面先採 9，再交舊 8 或異房 10；盤留 9 | F2/B3；FR-004、UI §3.4/5 | F02a–b，交付可控性待驗；Node 入口未見宣告 |
| C28 | 本機無延遲，雙頁前景逐手量確認到對手渲染；每手 ≤2 秒 | F2/B2/B3；NFR-001、SC-002 | NV01 |
| C29 | 由選單走同機、人機；線上顏色字體可見 | F1/F2；FR-017/018、UI §2 | F03a–c |
| C30 | 甲停同步，乙在 4.999／5 秒同步並落子；可行棋／等待拒絕 | B3 sync、B2 moves、Store sync/play、F3；FR-009 | D05、L01a–b、J02 |
| C31 | 甲 29.999 秒原憑證同步；復局只續甲 | Store sync/members、B3 sync、F3；FR-010/011 | D06、L02、J02 |
| C32 | 同頁重整或 HTTP 重啟；恢復同房席局盤回合 | F3、B3 sync；FR-011/015、SC-004 | J02、L03；已確認終局與訊息用 T07 |
| C33 | 丙拿對局房碼加入或自行同步；無法接席 | B1 join、B3 sync；FR-011/016 | L04a–b |
| C34 | 甲仍有資格，正常或暫停時離開；乙勝鎖盤 | B3 leave、F3、Store savedGame；FR-008 | L05、J02 |
| C35 | A，甲／乙同步；乙逾時勝，逾期甲時間不變 | B3 sync、Store sync/savedGame/members；FR-010、合約 | D07a–b、L06a–b |
| C36 | B，甲同步及獨立定時評估；等待，時間未重設 | Store sync/assessRooms、B3 sync；FR-010 | D08、L07、D20；定時保存暫停狀態列 R2 |
| C37 | B 的等待，乙於 50.999 秒同步；乙勝 | Store sync、B3 sync；FR-010 | D09、L08 |
| C38 | B 後 51 秒或 C，雙方到期；作廢且返回只讀 | Store sync/assessRooms、B3 sync；FR-010 | D10、L09、D21 |
| C39 | 無其他寫入，評估跨 5 秒及 30 秒；終局按資格保存 | Store assessRooms/savedGame；plan B3、FR-009/010 | D20–22；5 秒房狀態與排程接線列 R2 |
| C40 | 交易失敗再評估；回滾並以原在線時間重判 | B3/Store sync、Store assessRooms；plan B3、DBML | 排除整案，無可核實的公開故障控制，R3 |
| C41 | A，輪到甲且甲落合法手；拒絕、無棋步、已存乙勝 | B2 moves、Store play/savedGame/members；FR-005/010、合約 | D11、L10a |
| C42 | A，輪到乙且乙落合法手；拒絕、無棋步、已存乙勝 | 同 C41 | D12、L10b，保留角色差 |
| C43 | B，輪到誰由誰送合法手；拒絕、等待、不續期 | 同 C41 | D13a–b、L10c–d；首次房狀態的觀測限制列 R2 |
| C44 | C，當前席下合法手；拒絕、已存作廢 | 同 C41 | D14、L10e |
| C45 | A，甲離開拒絕／乙離開允許；皆保存乙逾時勝 | B3 leave、Store leave/savedGame/members；FR-008/010/016 | D15a–b、L11a–b |
| C46 | B，甲離開；拒絕、等待、兩席時間不變 | 同 C45 | D16、L11c |
| C47 | B，乙離開；乙仍有資格認輸，甲勝且無續期 | 同 C45，leave 合約 | D17、L11d |
| C48 | C，甲或乙離開；拒絕且保存作廢 | 同 C45 | D18、L11e；兩席同資格可共用案例 |
| C49 | A，甲送合法文字；拒絕，零新增、乙逾時勝 | B4 POST/GET、Store savedGame/members；FR-010/013/016 | T08a；HTTP 寫入歸因列 R1 |
| C50 | A，乙發訊；乙勝仍允許發訊 | 同 C49；FR-010/012 | T08b；R1 |
| C51 | B，甲與乙各自送合法訊息；甲拒絕、乙成功，維持等待 | 同 C49；FR-010/012 | T08c–d；R1、R2 |
| C52 | C，甲發訊；拒絕、零新增、保存作廢 | 同 C49；FR-010 | T08e；R1 |
| C53 | 正常對局落子／離開／發訊／讀訊，原在線時間不變 | B2 moves、B3 leave、B4 POST/GET、Store members；FR-010 | D19a–b、T09a–b；離席者時間列 R4 |
| C54 | 雙方各送一則後同頁重整；同序、暱稱、盤回合保持 | F4、B4 POST/GET、B3 sync；FR-012/015、SC-004/005 | T01、J03 |
| C55 | 丙以自有身分 GET／POST；不得洩露或新增 | B4 GET/POST、F4；FR-013/016、SC-005 | T02、J03 |
| C56 | 雙空格或 101 碼位；拒絕且不改清單 | B4 POST/GET、F4；FR-013 | T03a–b、F04a–b |
| C57 | 1、99、100 個含補充平面碼位；接受並保留原文 | B4 POST/GET；FR-013、合約 | T04 |
| C58 | 發送含標記的文字；對手讀到原字且無 b 元素 | F4、B4 POST/GET；FR-014 | F05 |
| C59 | 同 ID 重送或同時提交只一筆；兩席不同操作有唯一順序 | B4 POST/GET；FR-012/016 | T05a–b |
| C60 | 終局最後狀態與訊息已保存，重啟以原身分讀；原始結果與訊息仍在 | B3 sync、B4 GET、Store savedGame；FR-015 | T07 |

同步、排程、落子、離開、發訊可按各自資格觸發評估，不能代替另一個目標命令。Store 資料層隔離用在同期可寫命令較多的棋局；HTTP 行為與使用者旅程各保留。Domain 方法可測記憶體邏輯，無交易證據；D4 暫無已宣告的直接公開存取方法。
