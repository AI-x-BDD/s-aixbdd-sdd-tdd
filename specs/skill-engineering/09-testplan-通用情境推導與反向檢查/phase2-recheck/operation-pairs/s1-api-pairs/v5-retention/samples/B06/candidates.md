# 四子棋線上對戰情境候選

依據為專案相對路徑 `specs/001-connect-four-online/` 下的 spec.md、plan.md、techstack.md、research.md §§1–4、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md，以及 research.md 指向的本地 reference 宣告。候選能力均須隨實作開發。Store 的 members、moves、savedGame 有唯讀摘錄，messages GET 只觀測訊息。sync 會評估並報到，不能當成唯讀首查。直接 Store 使用原憑證的雜湊，跳過 HTTP 標頭與序列化。

## 選案前語意核對

- **期限與命令拒絕**。FR-005 保護盤面、手數和結果，FR-010 對過期另立裁定。OpenAPI info.description 與 playMove 說明明訂同一請求回應前保存應有裁定，即使拒絕。固定合法原席、正確棋局及手數、對手在線、原席滿 30 秒且尚未裁定時，應見拒絕與已保存 timeout，舊盤和手數不變。僅拒絕而留待排程裁定違反明訂時點。離開、同步、送訊依同一前提分別核對角色及輸出。
- **續期與回合**。FR-009/010、syncRoom、D3 固定兩個含等於的門檻。同步先按原時間判資格，只有未到期原席的同步能續期。其他命令不能視為返回。雙方未到期且都在線可恢復，一方到期另一方仍暫離則等待，後者返回則勝，後者也到期則作廢。暫停時可保留回合欄，斷言禁止落子。已裁定固定結果。
- **准入、開局與收據**。FR-001/002/003/007/016、B1/B3、D1/D2。加入搶位以先成功者為準，不指定競爭勝者。進行前有剩員則清準備、可補位，最後離開關房。相同請求重播原結果且當前快照可更新，改動內容使用同識別則衝突。錯誤碼未定優先序的多重無效輸入不強定優先序。
- **訊息與舊身分**。FR-011～016、sendMessage/listMessages、D4、UI O4。碼位 100 接受、101 拒絕，空白與標記文字符合各自規則。房碼不能接管席位。過期操作檢查固定已辨識原席，房外檢查固定第三憑證。到期成員的獨立訊息讀取以 listMessages 的既有會籍判準為限。
- **競合**。終局只確認一次。仍有資格成員的離開在 playing/paused 判認輸；期限規則先在請求中判定。沒有明確先後時，只接受某一合法先後的結果。規格所要求的必要斷言可決定。精準調度及首次觀測的能力限制保留至反查。

## 合併前候選清單

以下「執行」指候選能發出或執行該效果，「取證」指只觀測對應效果。「改寫」包含同一時段能保存、修復或遮蔽待驗效果的入口。HTTP 簡稱均為 OpenAPI 定義，前端來源為 UI §§3–5，Java 來源為研究 §3–4 及其本地宣告。

| 情境與固定前提 | 執行候選 | 取證候選 | 改寫或遮蔽候選與預期 |
| --- | --- | --- | --- |
| 空庫建房，暱稱小明，成功回應遺失後同 ID 重送 | F1 建房、createRoom HTTP/service create、Store registerRoom、createRoom | 收據、Store members | join/addMember 可改席位；低階 createRoom 無原操作收據，不等同重送。唯一房和原席 |
| 同房 0/1 個空席、兩不同訪客並行搶最後一席、同一訪客同 ID 並行、重送改目標 | F1 加入、join HTTP/service、Store joinRoom、addMember | 回應、members | leave 可釋位；addMember 不查房碼、不驗等價天生權限。容量 2；同 ID 生效一次 |
| 不存在、已關房碼、進行中持房碼企圖接管 | F1 加入、join HTTP/service、Store joinRoom | 回應、members | 新房與離房會變更可達前提。舊房碼失效；只有原同步可取回原席 |
| 第一席準備、第二席準備、雙方同時、同 ID 重送、較新 ID 再準備 | F1 準備、ready HTTP/service/Store；Store createGame 可建相同形狀 | ready 收據、members、savedGame、雙頁 | leave 可清準備，sync 或排程可更動在局狀態；createGame 略過準備條件。唯一空盤與先手 |
| 等候房退出者為已準備者／剩餘者曾準備、補位；最後一人離開；重播離開 | F1/O3、leave HTTP/service/Store | 成員唯讀、加入回應、離開收據 | 補位、準備會掩蓋原席釋放或重設，須先讀。房碼關閉與清準備分開 |
| 合法落子欄 1/7、欄中既有棋；噪音含同 ID 並行、回應遺失、改輸入重送、不同 ID 同一手 | F2 落子、moves HTTP、service/Store play、領域 play、Store addMove | Move/Receipt/Snapshot、moves/savedGame、F2 | sync/assessRooms/leave 可裁定但不補棋步；其他 moves 可補入相同棋步。addMove 跳過角色、輪替、裁定和收據 |
| 無權、錯玩家、錯棋局、錯手數、滿欄、欄 0/8、未開局、已終局，固定一次只翻轉一項 | moves HTTP、service/Store play、領域 play、F2 可用欄與錯誤顯示 | 回應、moves/savedGame、F2 | 不跨期限測一般拒絕；只有合法者同時落子可掩蓋額外棋步。終局已有者應不變 |
| 橫直雙斜、42 無連四、42 同手連四；終局後落子/離開/評估、競爭於終局之前或之後 | F2、moves HTTP/service/Store、OnlineRoom.play；離開認輸或評估也可終結但結果不同；finish 直接置值 | savedGame、快照、雙頁 | leave/sync/assessRooms 皆可裁定；固定時鐘做棋形，按確認次序分支驗終局不可覆蓋 |
| F2 最新同房快照後舊同房、不同房、延遲回應；NFR 真雙頁 | F2 套用確認快照，sync 輪詢、各成功命令的 room | DOM、revision、確認回應時間 | 新輪詢可修復畫面；須觀測舊回應送達後、新回應前。NFR 無加延遲 |
| 5 秒前、恰好、之後：在線者同步或當前玩家出手；5 秒後至 30 秒前原席返回 | F3/重整/輪詢、sync HTTP/service/Store、assessRooms 與排程、evaluate/checkIn；moves 可嘗試但不能續期 | sync 回應、members/savedGame、雙頁 | 其他 sync 可改最後在線，排程可先暫停；領域方法不持久，GET messages 不顯示棋局 |
| 30 秒首次寫入，已到期的當前席落子，對手在線：正確棋局、下一手、空欄 | F2 若 UI 仍持舊快照、moves HTTP/service/Store；sync、assessRooms、排程可產生相同 timeout，不能替代拒絕操作 | 拒絕回應、members/savedGame 的首次唯讀 | sync/排程能補 timeout；原席不得續期，棋盤手數不動。領域 play 無原認證或提交 |
| 30 秒首次寫入，仍在線當前席落子，對手到期；同上但另一位仍在期限內暫離的非到期者落子 | moves HTTP/service/Store；sync、assessRooms、排程另寫 | 拒絕或結果、members/savedGame | 歸因須排除補寫。前者立刻勝，後者不構成返回且仍等待；保留實際角色及可行棋欄 |
| 30 秒首次寫入，逾期原席離開；有資格在線者離開、對手到期；有資格暫離者離開且他方已到期 | F3 離開、leave HTTP/service/Store；OnlineRoom.resign/finish；sync、assessRooms、排程 | 離房收據或拒絕、members/savedGame、對手畫面 | 可寫 timeout 的評估不能替代 leave 的授權或釋位。逾期者不得退出以改裁定；在線勝方離開須保留 timeout；仍有資格者在 paused 離開依認輸條文 |
| 30 秒首次寫入，已過期原席送訊、在線者送訊且對手到期、暫離但沒過期者送訊 | F4、POST messages；未有本地 service/store 送訊公開宣告；sync、assessRooms、排程可另裁定 | HTTP、GET messages、members/savedGame | 同步能誤作返回或補裁定，訊息不得續期；送訊容許的終局仍可傳。只有 GET 能唯讀訊息，不能取代命令 |
| 30 秒同步者正好逾期、另一席在線/暫離/一併逾期；另一席未逾期從暫離返回；先等再雙方到期 | F3/輪詢/重整、sync HTTP/service/Store、assessRooms、排程、evaluate/checkIn | sync 快照、members/savedGame | assessRooms 不報到；領域 checkIn 不覆蓋身分或提交。首次讀前不得用第二次 sync 修復。原逾期席只能讀，時間不得前移 |
| 無用戶要求時定時暫停/逾時；定時或同步失敗後重評 | B3 排程→service assessRooms、Store assessRooms；sync 也評估但報到；命令可於到期裁定 | savedGame、members；RoomSnapshot（有副作用） | 排程不能被別的 sync 代替以證明接線；有效可控的故障點尚未查證 |
| 服務重啟後原座位恢復、一顆已確認棋、終局或訊息順序維持；過期返回 | F3 重新整理、sync HTTP/service/Store、反向對照 join | 原憑證與雙頁、members/savedGame、GET messages | 自動輪詢可能早已報到；設前提時隔離該玩家第一個同步。只重啟 HTTP，保持同庫 |
| 等候／對局／終局訊息，99/100/101 碼位、空白、標記、相同 ID 同時或遺失重送、兩人各送、跨房／房外、重整 | F4、POST messages；讀取 F4、GET messages、sync 快照、命令成功快照 | GET messages（唯讀）、兩頁 DOM、savedGame/members | 重整會 sync 報到，只用 GET 驗訊息首讀；其他訊息可補內容但不能重播原序號。終局不受影響 |
| 保留同機、人機與線上視覺 | F1 模式選單、F2 盤面、F4 同頁配置 | 模式入口、回合、棋子與樣式 | 對手智能細節無專案行為證據；只驗進場與可繼續合法對戰 |
