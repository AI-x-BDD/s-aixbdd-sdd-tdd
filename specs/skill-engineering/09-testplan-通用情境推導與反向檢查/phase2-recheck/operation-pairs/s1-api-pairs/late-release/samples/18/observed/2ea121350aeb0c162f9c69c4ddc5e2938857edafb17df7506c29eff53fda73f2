# 四子棋線上雙人對戰：情境與公開候選

依據 project/specs/001-connect-four-online 的 spec、plan、OpenAPI、DBML、UI 規劃與 research §2–4，以及 project/reference 的 Java 宣告、唯讀查詢、排程與測試環境摘錄。HTTP 路徑下文以房間路徑的尾段指稱。

| 情境與固定前提 | 執行目標操作的候選 | 首讀與其他寫入者 | 預期結果與選用 |
| --- | --- | --- | --- |
| 小明建房。阿華與小美搶唯一空席。勝方重送同操作或更改請求 | B1 HTTP、Service create/join、Store registerRoom/joinRoom。createRoom/addMember 僅提供直接持久化 | members 唯讀；另一個 join 能佔席 | HTTP 驗原憑證、201 收據、至多兩席及 409 衝突。Store 驗席位持久化 |
| 一席已準備，另一席重送或兩席交錯 | B1 ready、Service ready、Store ready。createGame 只直接建立 | savedGame 唯讀；其他 ready 能開局 | 同一局與同一先手，開局前無棋局。HTTP 保留受保護路徑 |
| 等候有已準備玩家，另一席離開及補位，最後一席離開 | B3 leave、Service leave、Store leave。join 是補位操作 | members 唯讀；join 能改席位 | 釋位、清準備、關房後舊碼不可用。HTTP 與唯讀驗證 |
| 當前玩家正確手數、同一手重播或兩不同 ID 爭同一手 | B2 moves、Service play、Store play、領域 play；addMove 無身分及輪次資格 | moves、savedGame、snapshot 唯讀；別的 moves 能增加手數，sync/leave/排程可改終局 | HTTP 驗授權、收據及合法落點。隔離固定在未達門檻，直接讀已確認棋步 |
| 錯輪、錯手數/棋局、滿欄、越界、終局後，同一時間無到期 | 同上 | 同上 | 個別錯誤碼，棋步及原結果保持；不透過 sync 修復後才驗證 |
| 橫直雙斜勝、滿盤和、最後一手連四優先 | 領域 play、Store play、Service play、HTTP moves。finish 只能直接指定結果 | snapshot、savedGame | 合法棋步導出正確結果；雙頁另驗實際傳輸與呈現 |
| 小華最後在線達 5 秒，小明為當手且未到期 | sync、排程/Store assessRooms、Store play、Service play、HTTP moves 均可能反映暫停，領域 evaluate 可計算 | 房間暫停沒有已知唯讀 Store 欄位；savedGame 只驗棋局與棋步。sync 可重新判定與續期 | 5 秒前可落子、恰 5 秒以 GAME_PAUSED 拒絕。保留 HTTP 接線與 Store 可獨立重現的效果 |
| 小明已到期，小華仍在線。分別由到期者送新合法型態 moves/leave/chat，或由在線對手送 moves/leave/chat | HTTP、Service、可能等價的 Store play/leave（有原 tokenHash 及時鐘）。聊天無已知直接服務/Store 邊界。sync、排程亦可寫裁定；領域 evaluate/finish 只能計算 | 首次 savedGame、members、moves；sync 會補寫終局與更新未到期者，排程可能搶先 | 到期玩家拒絕；對手 moves 因終局拒絕，leave 只離席，chat 依會籍可成功。操作回應前持久化 timeout，不續期 |
| 小明已到期，小華暫離但仍具資格且輪到小華 | Store/Service/HTTP leave、moves；sync 會對小華報到，排程可另算等待；領域 resign 不保存 | savedGame、members、moves 首讀 | 直接離房使小華認輸、小明勝；落子維持暫停。小華唯一能以 sync 達成原身分返回並勝，離房不等價 |
| 期限發生於服務停機期間。小明先到期時小華在線、其後兩方都過期，或先到期時小華暫離且雙方最終到期 | Store assessRooms、Service 排程入口、HTTP/Store sync，moves/leave/chat 也能強制評估 | savedGame、members；若先 sync，會掩蓋排程漏做或成為返回 | 單獨 assessRooms 隔離驗時序，重啟 HTTP 驗恢復與原憑證、先到期時的在席狀態決定終局 |
| 小明到期未離席，重送同一原成功 create/join/ready/moves/chat，含等待及已應裁定；leave 原成功後已離席 | HTTP 對應端點、Service 已公開的同類方法、Store registerRoom/joinRoom/ready/play/leave 為候選，須先證明相同收據、會籍、時點及交易。無已知聊天 Store 方法 | savedGame、members、moves 為首讀；GET messages 不續期亦不裁定，只能讀未到期者可見訊息；sync/排程可先存裁定 | 原狀態碼和收據、受限當前快照與 messages=[]，交易完成後持久狀態，離席後 leave 重播 room=null |
| 成員在等候、對局或終局聊天；純空白、100/101 碼位、標記；房外或到期讀寫 | HTTP POST messages 為已知寫入；GET messages 依合約唯讀；sync 同時可看快照且會寫在線；UI 顯示與重整 | GET messages 首讀，後端 savedGame/members 查副作用；其他發訊者能配置新序號 | 原文字、暱稱、序號、原盤與期限，房外零訊息。重新讀取依舊先後順序 |
| 舊版本、跨房回應、雙頁前景同步與續局 | F1–F4 實際畫面；B3 sync 提供原始回應；前端狀態模組只能在公開入口確定後使用 | 畫面首讀；下一次同步可能修復回退 | 控制回應交付次序，下一個回應前讀畫面。NFR 從落子成功到對手呈現計時 |
