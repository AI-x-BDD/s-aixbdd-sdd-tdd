# Phase 2 步驟 5 選案

以 [candidates.md](candidates.md) 的 C01–C80 為母集。箭頭後的部分文字在原檔為方框，以下依仍可辨識的操作、入口、需求及專案合約確定預期。來源路徑以 project 為根。下列代號對應本階段草稿的案例。

- 規格 S＝specs/001-connect-four-online/spec.md。合約 H＝specs/001-connect-four-online/contracts/openapi.yaml。V＝specs/001-connect-four-online/ui/plan.md。D＝specs/001-connect-four-online/data/data-model.dbml。P／R＝同目錄 plan.md／research.md。
- HTTP 簡稱 rooms、join、ready、moves、leave、sync、messages 均指 H 的路徑。Store 指參考宣告中的 OnlineRoomStore，實際接線與寫入待實作驗證。
- 時間組合以操作開始前固定。如果 A 到期，B 的在線／暫離／到期分別導出 B 逾時勝／等待／作廢。各操作保留其原憑證、可達前提與業務效果。

| 候選 | 實際入選情境與預期 | 使用入口與來源 | 去向 |
| --- | --- | --- | --- |
| C01–02 | 小明用新頁建房；同憑證同鍵重送或遺失回應仍為原席與收據 | rooms、F1、Store.registerRoom；S FR-001/015/016、H | 1D01、1B01；畫面併 1J |
| C03–07, C09 | 空席正常加入、滿席拒絕、未建立與已關房碼、不同人競位、同人重送、進行／終局不可接管 | join、F1、Store.joinRoom；S FR-001/002/007/011/016、H | 1D02–03、1B02–05、1F01；正常畫面併 1J；addMember 僅前置候選 |
| C08, C78 | 同憑證同鍵換動作、目標或輸入拒絕；兩房合法請求競爭同鍵只提交一家 | ready/join/moves、Store.ready；H info、D D1 | 1D06、1B06；跨房併同一收據約束、分案驗交易 |
| C10–13 | 第一席準備不開局；第二席開一局、兩席重疊仍一局；同鍵／新鍵再準備；房外不准備 | ready、Store.ready、F1；S FR-003/016、H、D D2 | 1D04–05、1B07–09、1J；createGame 僅前置候選 |
| C14–20, C24 | 合法重力及換手；以有效玩家分別測錯人、手數、棋局、滿欄、越界、終局及未開局；房外另測 | moves、Store.play、領域 play 可驗棋理、F2；S FR-004/005/016、H | 1D07、1B10–17；Oracle 共用、不同錯誤分案 |
| C21–23 | 同手重疊或回應遺失只落一次；不同鍵同手最多一筆；末手重送及與仍具資格者離開競爭只確定一次 | moves／leave、Store.play／leave、savedGame；S FR-005/006/008/016、SC-003 | 1D08–09、1B18、2D05；重送合併為資料列 |
| C25–29 | 合法終局前綴後完成直、橫、雙斜或第 42 手；無連四才和局 | moves、Store.play、F2；S FR-006、H | 1D10–11、1J；連四方向共用案例，滿盤同時連四獨立 |
| C30–32 | 兩頁同盤同手數；版本 9 後晚到 8 或舊房回應；第 1 手確認後 2 秒內對方呈現 | sync／命令快照、F2、待建狀態協調；S FR-004/NFR-001/SC-002、V | 1B19、1J、1F-02；單次可斷言的 2 秒併旅程 |
| C33–38 | 等候房離席清準備並補位、末位離開舊碼失效；重送回原收據；進行或仍合資格暫停時認輸；終局離席原判保留；房外拒絕 | leave/join、Store.leave／joinRoom、F1/F3；S FR-007/008/016、H | 1D12–14、1B04、2D04–05、2B01–02、2F01 |
| C39–42 | 4.999 秒仍可行棋；5 秒暫停；29.999 秒原憑證可同步恢復；暫離者單靠落子不能恢復 | moves／sync、Store.play／sync；S FR-009/010/011、H | 2D01–03、2B03、2J |
| C43 | 未到期暫離者傳訊不續期，主動離席依原資格認輸 | messages／leave、GET messages、Store.leave/members；S FR-008/010/012、H | 3B08、2D04；已離席者 lastSeenAt 的不可讀限制列風險 |
| C44–45 | 原頁重整、保留原資料庫重啟後續原盤；房碼訪客及已離席舊憑證同步拒絕 | F3、sync、Store.sync、savedGame；S FR-011/015、SC-004、H | 2J、2B04–05、3J／3B07 |
| C46–51, C80 | A 正好到期同步，B 在線或暫離；B 於自身期限前返回或也到期；原到期憑證只讀；無請求定時評估及裁定後重啟 | sync、Store.sync／assessRooms、savedGame／members、F3；S FR-010/015、P B3、H | 2D06–09、2B06、2J；直呼評估另保留背景整合 |
| C52–55 | 到期落子依 A/B 發起角色及 B 資格分列，固定原回合，皆拒絕落子但先保存等待／逾時勝／作廢 | moves、Store.play、savedGame／moves／members；S FR-005/010/016、H info/moves | 2D10、2B07；同步、排程、離開、訊息只列干擾者 |
| C56–60 | 到期離席依 A/B 角色與 B 資格分列；A 已到期不能離席；仍合資格 B 離席照已裁定／暫停規則處理 | leave、Store.leave、savedGame／members；S FR-008/010/016、H info/leave | 2D11、2B08；保留 B 認輸時機；以原命令及唯讀觀測取證 |
| C61–65 | 到期訊息依 A/B 角色與 B 資格分列；逾期者不發送；仍有資格 B 可送出，期限效果照常 | POST/GET messages、savedGame／members；S FR-010/012/016、H info/messages | 3B09；無等價具名 Store/Service 寫入，保留 HTTP，歸因限制列風險 |
| C66–68 | 等候、對局、終局傳讀；重啟保持順序和棋局；訪客讀寫或同步無內容 | POST/GET messages、F4、sync、savedGame；S FR-012/013/015/016、SC-004/005、H | 3B01–03、3B07、3J；房外同步與 2B04 共用 |
| C69–73 | 空白、101 碼位拒絕；1/99/100 個非 BMP 碼位；標記純文字；同鍵只一則；不同人同時送均保留 | POST/GET messages、F4；S FR-012/013/014/016、H、V | 3B04–06、3B10–11、3F01–02 |
| C74–76 | 同機及人機各有可用棋盤及輪替；線上顏色與字型依 UI | F1/F2；S FR-017/018、V | 1F03–05 |
| C77 | 公開交易操作遇中斷，先唯讀檢查無半套變更再重試；定時評估獨立 | Store.registerRoom/joinRoom/ready/play/leave/sync/assessRooms、Connections；P B3、R §3、D D1–D3 | 1D15、2D12；中途故障注入能力待驗，單純拒絕連線只證明未開始 |
| C79 | 已確認第一手、原發起者到期後同鍵重播，原收據、當前裁定分別檢查 | moves、Store.play、savedGame；H info、S FR-010/016 | 2D13、2B09；與一般重送分開 |

共同排除的替代用法：Store.createRoom/addMember/createGame/addMove 僅能建立資料，OnlineRoom 的 play/resign/evaluate/checkIn 只驗領域；members/savedGame/moves/GET messages 只用於讀取可觀測結果。同步、定時評估與其他受期限約束的命令能各自裁定，保留其自身情境。
