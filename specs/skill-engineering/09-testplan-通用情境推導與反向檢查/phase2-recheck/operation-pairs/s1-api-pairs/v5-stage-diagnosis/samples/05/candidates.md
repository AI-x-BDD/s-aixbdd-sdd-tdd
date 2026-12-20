# 四子棋線上雙人對戰｜合併前情境候選

來源以下皆相對專案根。所提 HTTP、Store 與畫面入口待實作或接線驗證。

- 產品規則：`specs/001-connect-four-online/spec.md` 的 FR／SC／NFR 與 US 驗收情境。
- 端點與狀態：`specs/001-connect-four-online/contracts/openapi.yaml` 的 `info.description`、`paths`、`components.schemas`。
- 保存與競態：`specs/001-connect-four-online/data/data-model.dbml` 的 D1～D4、`specs/001-connect-four-online/plan.md` 的 B3 交易說明、`specs/001-connect-four-online/research.md` §2–4。
- 畫面：`specs/001-connect-four-online/ui/plan.md` §2–5。

## 語意檢查結果

- 固定有效會員、合法請求格式與同一期限時點。FR-005 保護被拒落子的棋局。OpenAPI `info.description`、`playMove` 明定 FR-010 的獨立裁定例外。未到期的一般拒絕須保留結果；達期限而已具裁定條件時，拒絕仍須在回應前完成並保存裁定，且棋盤與手數維持。不能以拒絕為理由延後裁定。
- 固定對局尚未裁定與某席最後在線正好滿 30 秒。FR-010 與 `syncRoom` 依另一席在線、暫離未到期、已到期，分別決定勝負、等待、作廢。離開只有仍具資格且在期限裁定後仍是進行或暫停時，才生效為認輸。依合約已確定終局不能覆蓋。未授權或格式不合法的請求沒有規格支持替房間觸發評估，期限候選使用可達的原席位與合法請求格式。
- 明文數值與可判定行為足以選案。相同條件同時命中數個拒絕理由的代碼優先順序、終局後已過期席位的訊息讀取會籍邊界、排程調度的實際可控制性皆限制個別斷言。以分離拒絕前提及現有契約可確認的資格／時間行為規劃，不對未定格式或實作能力寫死結果。

## US1 候選

| 操作與前提 | 可觀察結果與候選公開邊界 | 來源 |
| --- | --- | --- |
| 暱稱小明首次建房；同憑證同請求重送；兩次重疊 | HTTP create 原房碼、原席位、同收據；Store registerRoom 為持久准入候選；createRoom 缺收據 | FR-001、FR-016、createRoom |
| 無暱稱、無房碼兩種輸入 | 表單各顯示缺少的欄位；HTTP 分別拒絕 | FR-001、UI §5、CreateRoom/JoinRoom |
| 有空席加入；滿席加入；不存在；閉房碼；開局後外人持房碼；同憑證再入 | HTTP 回原房唯一席位或拒絕、成員數不增；Store joinRoom 可做准入，addMember 可直接改席但不代替房碼授權 | FR-001、FR-002、FR-011、FR-016、joinRoom |
| 有一個空席且小華、小美爭同一席；同小華重送同一次加入；回應遺失後重送 | 競爭至多一人接受；相同請求兩次回同一席；不得再分配 | FR-002、FR-016、joinRoom、D1 |
| 同憑證同 ID 改暱稱；同 ID 跨動作、目標或憑證 | 前三者衝突且原結果保留；不同憑證的同值可分立 | FR-016、OpenAPI 摘要、D1 收據鍵 |
| 一席準備、該席重送、新 ID 再準備；兩席準備同時；第二席回應遺失重送；兩種合法先手 | 首席無棋局；僅一局空盤；重送同收據，新準備不得重開；HTTP ready、Store ready 可執行，createGame 可另寫但跳過準備資格；savedGame 讀回；雙頁確認一致 | FR-003、FR-016、markReady、D2、UI §3–4 |
| 原頁仍在等房時小華離開；小明已準備；新人補位；小明最後離開；舊碼再加入 | 可補位且準備清除；孤房關閉；HTTP leave、Store leave 為行為邊界；再加入是獨立的准入檢查 | FR-002、FR-007、leaveRoom |
| 合法首手欄 1；同欄第二手；合法上界欄 7 | 一手一格、向上堆疊、換手，HTTP moves／Store play；Domain play 計算性覆蓋；addMove 只寫步 | FR-004、FR-005、playMove、GameSnapshot |
| 輪錯、同局過時手數、新手數但錯局、滿六格欄 3、欄 0／8、終局後、未開局、房外合法格式、重送與兩種不同操作爭同手 | 一次只改一個拒絕條件；HTTP 依契約拒絕且盤、手、結果不變；同操作雙回原收據；不同操作不多落子；Store moves/savedGame 首讀保存值 | FR-005、FR-016、SC-003、playMove |
| 第 7 手直連四；第 7 手橫連四；正／反斜連四；滿盤無連四；第 42 手同時滿盤與連四；棋局只差一手尚未勝 | Domain 勝負案例可用欄序列先建立局面；HTTP、雙頁仍須確認勝方與鎖盤；終局後動作不得覆蓋 | FR-006、SC-001、GameSnapshot、D2、UI §4 |
| 先畫版本 9 後交付同房版本 8；其他房更高版本；兩個前景頁面無加時延 | 盤、回合、手數維持當前；對手 2 秒內見到新狀態；瀏覽器已接合約後測 | FR-004、NFR-001、SC-002、UI §3.4、§5 |
| 同機與人機各落一手；回模式選單；線上桌遊可由鍵盤操作 | 保留可觀察的輪替及人機回手；背景／棋色／字體依 UI 規劃 | FR-017、FR-018、UI §2、§3.3 |

## US2 候選

小明 A 原始在線 t0，已有一手、保留欄 1 底格。小華 B 分別在 t0、t1、t25 或 t26 同步以符合前提。各事件固定時間後於隔離房執行，A/B 互換時保持輪到送出落子的角色。欄序不能只改角色卻維持錯誤輪次。

| 結果／前提組合 | 候選公開入口、首次觀測 | 來源 |
| --- | --- | --- |
| A 未滿 5 秒、滿 5 秒、超 5 秒未同步，B 在線且輪到 B | B 的合法落子對照接受／拒絕；B 同步可改寫；排程可改寫；Domain away/evaluate 只算；Store play 有成員與手數，moves/savedGame 首讀棋步 | FR-005、FR-009、playMove、syncRoom、D3 |
| A 暫離但 30 秒前回來；B 在線 | A HTTP sync／Service sync／Store sync 續期並復局；Domain checkIn 算狀態、無交易；其他操作不續期 | FR-010、FR-011、syncRoom |
| A 29.999999 秒、30 秒、30.000001 秒；B 在線 | 前者 A sync 回原席；後兩者 A sync 僅讀、不可續期且須在回應前保存 B 勝；B sync 或排程可替它完成；首讀 members、savedGame | FR-010、syncRoom、OpenAPI 摘要、D3 |
| A 30 秒；B 暫離未到期；A 先回；B 先回；B 一直未回至也到期 | A 返回維持等待且不續期；合法 B 返回保存 B 勝；B 也到期保存 void。Store sync、排程可另觸發；Domain evaluate/checkIn 只驗值；members/savedGame 取證 | FR-010、US2-4、syncRoom、D3 |
| A 與 B 同時達 30 秒；任一先請求 | 作廢且無勝方，兩席不可再行棋。Store assessRooms／sync，回應後保存值；不只看稍後最終狀態 | FR-010、syncRoom、D2、D3 |
| 明確逾期的 A 送欄 2 落子，A 原為當前玩家，B 在線／暫離未到期／同時到期 | 逾期拒絕，盤面不動，也不能延後裁定。分別要 B 勝、仍等待、作廢；HTTP／Service play、Store play、Domain play/ evaluate 候選，moves/members/savedGame 首讀 | FR-005、FR-010、playMove、D2/D3 |
| 仍在線且為當前玩家的 B 落子，A 先到期；尚未到期卻暫離、且為當前玩家的 B 落子 | 前者拒絕且保存 B 逾時勝；後者不得當成返回而落子，保持等待、時間不變；入口同上，角色與決策不同 | FR-009、FR-010、playMove |
| 逾期 A 送有效離房，B 在線／暫離未到期／同時到期；在線 B 於 A 到期時離房；未到期暫離 B 於 A 到期但仍等待時離開 | 逾期 A 拒絕且不釋位、不重設、各期限結果依 FR-010；在線 B 先確定期限終局，不得變認輸；暫離 B 合法離開才判認輸。HTTP／Service leave、Store leave；Domain resign/finish 缺授權與持久化 | FR-008、FR-010、leaveRoom、D2/D3 |
| 逾期 A 送合法訊息，B 在線／暫離未到期／同時到期；在線 B 於 A 到期發訊；未到期暫離 B 仍有會籍發訊 | 逾期 A 拒絕，訊息不增、期限維持或裁定；其他有權者合法發訊仍須適用期限且不會被當成返回。HTTP POST messages 是已定義執行入口；GET messages 只讀；Store 沒有訊息公開命令的證據 | FR-010、FR-012、FR-013、sendMessage、D2–D4 |
| 未到期 A 落子、離房、發訊、GET 訊息，各自檢查在線時間；B 在 A 逾期後返回 | 合法業務效果與在線續期分開。Store members 首讀時間。離房後有效席位消失，不能以不存在的有效席位觀測原時間 | FR-008、FR-010、OpenAPI `listMessages`、D3 |
| 完全無請求越過 5、30 秒；切到對手暫離後再到期；定時與合法同步的兩種先後 | Store assessRooms 可直接評估；啟動服務允許定時處理；不是由後來的 probe 補寫。測試排程掛接缺可證明實際順序的能力 | FR-009、FR-010、plan.md B3、research §3–4 |
| 對局中仍具資格離開；暫停仍具資格離開；重送離開；終局後離開；非本房成員離開 | 原對手獲勝、已確認終局保留；無權者不變；重送僅原收據。HTTP leave／Store leave，savedGame 首讀 | FR-008、FR-016、leaveRoom |
| 原頁重整、服務保留 DB 重啟；房外拿房碼；原玩家過期後重啟再試 | 原座位、盤、手、輪替、結果完好，後續有權情形依期限。終局勝負、過期資格與時間不變；先讀保存值，之後才同步 | FR-010、FR-011、FR-015、SC-004、syncRoom、D1–D4 |

## US3 候選

| 操作與前提 | 可觀察結果與候選公開邊界 | 來源 |
| --- | --- | --- |
| 成員小明送「你好」，小華送「換你了」；回應遺失重試；同時不同訊息；同一操作重疊 | POST messages 收據與 GET messages 讀回發訊者及順序；只有不同操作才新增，room revision 可更新但不改棋步與輪替 | FR-012、FR-015、FR-016、send/listMessages、D4 |
| 空字串、純空白；99、100、101 個碼位含非 BMP 符號；原樣保存前後空格 | 合法邊界確認原串、超限或空白拒絕且舊清單順序維持；不固定空字串 schema 與業務拒絕理由優先順序 | FR-013、SendMessage、D4 |
| 另一房與無房訪客分別持房碼讀寫；原兩席正常可讀 | GET/POST 拒絕且房外 0 訊息、既有列表不變 | FR-013、FR-016、SC-005、listMessages |
| 小明傳文字 <b>將軍</b>；同房原頁重整；服務重啟後再讀；終局讀寫 | 畫面是原樣文字、無標記節點；GET messages 是唯讀順序證據；sync 有續期，僅承擔續局旅程 | FR-012、FR-014、FR-015、SC-004、UI §3–5 |
