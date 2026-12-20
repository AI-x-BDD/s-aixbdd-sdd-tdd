# 四子棋線上雙人對戰｜情境候選

來源皆相對專案根。S = `specs/001-connect-four-online/spec.md`，P = 同目錄 `plan.md`，C = `contracts/openapi.yaml`，D = `data/data-model.dbml`，U = `ui/plan.md`，R = `research.md`。R §2–4 引用 `reference/connect-four/backend` 的 Service、Store、Domain、Controller、Scheduler 與測試環境宣告。依 S、C、D，5 秒暫離、30 秒逾期皆含等號，只有 sync 續期。合法身分觸發的逾期判定在回應前保存，即使操作遭拒。離開若先已有逾時終局只能離房，尚未有終局且發起人有資格則認輸。棋盤和手數在拒絕時維持，裁定可獨立更新。

## 未合併候選

| 情境與前提 | 目標操作的公開候選 | 首讀與競爭寫入者 | 預期、依據與初選 |
| --- | --- | --- | --- |
| 建房與重送，含跨目標同 ID | UI 建立房間、HTTP POST /api/online/rooms、Service.create、Store.registerRoom；createRoom 僅基礎寫入 | 收據與 room，Store.members；另頁重送及同憑證不同操作 | 同房同席同收據，不同動作或輸入衝突；S FR-001/016、C createRoom、D D1。保留 HTTP 與 UI；Store 用於隔離準備。 |
| 單空席兩人競爭；已滿、關閉及不存在房碼 | UI 加入房間、HTTP POST /api/online/rooms/join、Service.join、Store.joinRoom；addMember 僅基礎配置 | 收據、Store.members；其他加入及離開 | 一人取得空席，重送取得原席位，滿房及無效碼分支；S FR-002/016、C joinRoom、D D1。選 HTTP，UI 驗成功及錯誤。 |
| 第一席準備、第二席開局、原操作重送或新 ID 重按 | UI 準備、HTTP POST /api/online/rooms/{roomId}/ready、Service.ready、Store.ready；createGame 只造棋局 | savedGame/members；雙席 ready 或重送 | 第一人不開局，第二人僅開一局，空盤且同先手，兩個固定抽籤輸出；S FR-003、C markReady、D D2。 |
| 等候一人離開、最後一人離開、離開重送或房外離開 | UI 離開房間、HTTP POST /api/online/rooms/{roomId}/leave、Service.leave、Store.leave | members、leave 收據；新加入或重新 ready 前先讀 | 釋座、清準備、可補位；最後一人離開使碼失效。S FR-007/016、C leaveRoom。 |
| 合法落子、同手同時重送、舊手/非當前/滿欄/越界/終局/房外 | UI 欄按鈕、HTTP POST /api/online/rooms/{roomId}/moves、Service.play、Store.play、Domain.play；addMove 無完整資格與裁定 | moves、savedGame；另一落子、sync/定時評估、leave | 重力及恰一次輪替；拒絕時棋步不變；無期限交錯時結果也不變。S FR-004/005/016、C playMove。 |
| 四方向連四、42 手無連四、42 手有連四、終局後重送 | 同上；Domain.finish 是直接指定結果，Domain.resign 是別的終局，sync／定時評估另寫逾時 | 回應和 savedGame，在下一操作前讀 | 連四先於和局；勝方及棋步持久且後續操作不得覆寫。S FR-006/016、C playMove、D D2。 |
| 舊或異房回應晚於新盤；2 秒同步 | F2 畫面；HTTP sync 提供快照而會更新在線，不能當唯讀檢查 | 雙頁 UI／分開控制回應送達次序，並觀察回合及手數 | 顯示新版，兩前景頁從確認至對手可見最多 2 秒；S FR-004/NFR-001、C syncRoom、U §5。 |
| 對局未逾時或暫停中，仍具資格成員主動離開 | UI 離開房間、HTTP leave、Service.leave、Store.leave；Domain.resign 無持久化 | savedGame 與 members；兩端 sync、定時、另一離開或制勝落子 | 離開本身結算認輸，對手獲勝；重送保持原收據，拒絕房外操作。S FR-008/016、C leaveRoom。 |
| 4.999999、5、5.000001 秒；在線且輪到的成員落子 | HTTP moves、Service.play、Store.play；Domain.play 不含完整授權、交易，evaluate 不落子 | moves、members、savedGame；sync/定時及先前停留造成的暫停 | 5 秒前允許，5 秒起拒絕且不下子；S FR-009、C playMove、D D3。 |
| 仍有資格的暫離原玩家，29.999999 秒原頁回來；重啟同 DB；房碼接管 | UI 重整、HTTP sync、Service.sync、Store.sync、Domain.checkIn；join 另行准入 | members/savedGame、sync 回應；背景評估、另一頁 sync | 只 sync 可更新本人時鐘，保留房座與走法；join 不可接管；S FR-010/011、C syncRoom。 |
| 30 秒到期；A 到期，B 在線合格且輪到 B | HTTP moves、Service.play、Store.play；HTTP leave、Service.leave、Store.leave；HTTP sync、Service.sync、Store.sync；HTTP POST messages（無已證實 Service/Store 送訊息）。各自為同類入口，四個操作不能互換 | members/moves/savedGame，B4 可另用 GET messages；可讓斷言誤通過的有同步和排程，leave 或制勝落子則可另改終局 | 回應前提交 timeout/B；落子拒絕、離開只離房、sync 回終局、消息依合格會籍處理且不得續期。S FR-010/016、C 全域／各路由。 |
| 30 秒到期；A 為到期原身分且輪到 A，B 在線 | 候選同上，須用 A 的原身分，不能以房外訪客代替 | 同上；B 的 sync 與定時可先裁定，A 的 sync 亦能裁定但不能續期 | timeout/B，A 的落子、離房、送訊息遭拒；A 同步可讀且不續期。S FR-010、C 全域／各路由。 |
| A 到期，B 仍具資格但暫離；A 在 30 或 30.000001 秒接觸房間 | 同上，A sync 可讀，其他期限內行為不能替代 A 發起 | members/savedGame、sync 回應；B sync 會令 B 勝利，定時到 B 期限會作廢 | 先等待，A 不續期；S FR-010、C syncRoom、D D3。 |
| A 到期，B 仍具資格但暫離；B 發起操作 | 同上，B 身分固定；Domain.evaluate 不構成 B 返回，Domain.checkIn 只對應 sync 的部分效果 | 先讀 members/savedGame 以及 GET messages；另一 sync 可恢復，定時可能到期，leave 可另定勝負 | B sync 返回且勝利；B 落子不因操作而返回，仍暫停；B 留言不續期；B 合資格離開仍判認輸。S FR-008/009/010、C 全域／各路由。 |
| 雙方同秒到期或先後到期，沒有任何有效返回 | Store.assessRooms、產品定時處理、HTTP sync/Service.sync/Store.sync；到期成員的 HTTP moves/leave/POST messages 與已知同角色下層 | savedGame/members，首次讀前禁止第二個核對期限的命令；Domain.evaluate 只可佐證計算 | 作廢、無勝方，之後返回不可覆蓋；S FR-010/016、P B3、C、D D2/D3。 |
| 到期後重送原成功操作；已裁定後再執行操作 | 各原命令及負責層；sync 只有快照，定時是另一寫入來源 | 原收據、savedGame/members/GET messages；重送前後比對同一步、訊息、結果 | 原收據重播且新期限狀態仍按約處理，原已定終局不變。S FR-010/016、C 全域。 |
| 期限交易失敗後再評估 | Store.assessRooms、Store.sync、同等 HTTP 路由；Domain.evaluate 無交易 | 首讀 members/savedGame；隔離其他 sync/排程；同一時間再重入 | 按原時間重判、無半套提交；P B3、D 同交易。缺少可重現公開失敗注入，保留風險。 |
| 聊天 99/100/101 碼位、空白、原字串、授權、同 ID，重整／重啟與終局讀回 | UI 聊天、HTTP POST messages；HTTP GET messages 為唯讀，sync 會更新在線；無已確認 Store 聊天寫入或查詢 | GET messages、savedGame/members、畫面；其他成員發訊或 sync 可能掩蓋錯誤 | 字數以碼位，順序、原文、不洩漏且不動棋局或期限，重送只一次。S FR-012～016、C sendMessage/listMessages、D D4、U §4–5。 |
| 同機雙人、人機、線上外觀 | 模式選單與各棋盤 F1/F2，無等效後端操作 | 畫面、可操作欄、樣式值 | 入口可玩、指定棋色/字體；舊人機完整策略未提供。S FR-017/018、U §2–4。 |

全部入口均為規劃邊界。直建 Store 搭配容器可避開 HTTP context 的定時程序，並保留持久層交易；是否等效依各方法所證實的角色、時間參數與寫入責任判斷。憑證到 tokenHash 的接線仍由 HTTP 驗證。未確認 HTTP 可停排程，單憑凍結時鐘不能排除同時定時評估。
