# 四子棋線上雙人對戰｜情境與公開邊界候選

來源：project/specs/001-connect-four-online 下的 spec.md（US1–3、FR-001～018、NFR-001）、contracts/openapi.yaml（頂層說明及各路徑）、data/data-model.dbml（D1–D4）、ui/plan.md（§3–5）、plan.md（B3 定時交易）、research.md（§2–4）。服務與 Store 宣告只證明可呼叫的形狀。

| 情境與預期 | 執行目標的公開候選 | 首讀及其他寫入 |
| --- | --- | --- |
| 建房首次與同鍵重送、兩人爭最後一席、房滿與關房 | HTTP/服務 create、join；Store registerRoom、joinRoom；底層 createRoom、addMember 無完整收據交易 | 回應與 Store members；另一 join、leave 會改席 |
| 雙準備只開一局、同鍵重送及不同先手 | HTTP/服務/Store ready；Store createGame 僅建資料 | members、savedGame；後續 ready 可補開局 |
| 等候離開釋位清準備、最後離房使碼失效 | HTTP/服務/Store leave | 先 members，再 join 判斷能否補位或舊碼失效 |
| 重力、錯輪/手/棋局、滿欄、越界、終局；同鍵及異鍵並行 | HTTP/服務/Store play，OnlineRoom.play 驗棋規，Store addMove 只寫棋步 | savedGame/moves；另一 play、leave 或逾時可改效果 |
| 橫直雙斜、滿盤和局、末手連四優先 | OnlineRoom.play/snapshot；HTTP/服務/Store play 涵蓋交易；OnlineRoom.finish 直接定結果 | savedGame；同步、定時及離開各可裁定 |
| 舊 revision、顯示同步、既有模式、配色字體 | 瀏覽器與前端公開狀態入口，接真 HTTP 的雙頁流程 | 棋盤、回合、確認回應及瀏覽器量測；HTTP 不證明 DOM |
| 5 秒前/等於/後，合法輪到的在線對手落子遭暫停 | HTTP/服務/Store play；OnlineRoom.evaluate 與 play 僅算規則；sync/assessRooms 可先暫停 | 回應、savedGame/moves、members；同步會續期 |
| A 到期、B 在線：A 新落子、離房、發訊、同步、原成功重播；首讀須為 timeout 勝方 B，A 不續期 | 各 HTTP；play/leave/sync 有服務及 Store；聊天及其重播只有 HTTP 確定；OnlineRoom.evaluate/checkIn 只能算結果 | savedGame、members、moves、仍有權 B 的 GET messages；assessRooms、其他同步可先裁定 |
| A 到期、B 在線：輪到 B 的落子被終局拒絕，B 同步、離房只移席、發訊可成功 | 同上各入口，B 具資格，與 A 拒絕分支不同 | savedGame、moves、members、GET messages；排程、同步可先補寫 |
| A 到期、B 暫離未到期：B 直接離房判認輸、A 勝 | HTTP/服務/Store leave；OnlineRoom.resign/evaluate 缺資格與提交；sync 使 B 在線而改判逾時，assessRooms 只留下等待 | 首讀 savedGame、members；離席後無法由 members 讀 B 的歷史時間 |
| 同一等待前提：A 新命令、同步與重播；B 落子、發訊、同步；B 未返回後也到期 | 對應 HTTP；play/leave/sync 的服務和 Store；assessRooms 能獨立提交作廢；OnlineRoom.evaluate/checkIn 計算等待、返回與作廢 | A 不續期及無聊天；B 落子暫停、發訊不續期、同步才返回並得 timeout；雙到期 void。首讀避免同步修復 |
| 延後或重啟才評估：B 在 A 到期當刻在線，但評估時已暫離或到期；同時間兩席到期 | HTTP 操作、Store assessRooms、OnlineRoom.evaluate；直接 Store 以 Clock 控制且不啟 HTTP context | savedGame 首讀；先同步會改時間、寫入來源 |
| 原憑證收據重取、已離席原離房重取、同鍵異內容或憑證 | 各原 HTTP；Store registerRoom/joinRoom/ready/play/leave 可測部分，無聊天 Store 宣告 | 比較原收據與當前快照；savedGame/members/moves 或有權者 GET；同步、排程會先裁定 |
| 未到期原位返回、重啟、持房碼訪客 | 原頁重整、HTTP/服務/Store sync；join 驗不能接管。OnlineRoom.checkIn 只計算 | 原席、棋盤、回合、結果；另一席同步會影響在線條件 |
| 聊天空白、1/99/100/101 碼位含非 BMP、房外及到期權限、純文字、同鍵重播、重排及重啟 | HTTP GET/POST、UI O4、同步快照。無 Store/服務聊天宣告 | GET 唯讀；savedGame 保護棋盤；同步會續期；其他發訊會插入序號 |
| 回應遺失重試、交易中斷 | 原 HTTP 與 Store 交易操作；Connections 支持隔離資料庫，精確交易內故障控制待驗 | savedGame/moves 或 GET 首讀；成功重播不足以證明部分寫入已回滾 |

Store 的 members/moves/savedGame 是 SELECT。直接建構 Store 不啟動 online context 或排程；startHttp 則會載入 online profile，Clock 本身不能隔離排程。領域 play/resign/evaluate/checkIn 無授權、收據與資料提交。最新 HTTP 合約優先於參考宣告的回應形狀。
