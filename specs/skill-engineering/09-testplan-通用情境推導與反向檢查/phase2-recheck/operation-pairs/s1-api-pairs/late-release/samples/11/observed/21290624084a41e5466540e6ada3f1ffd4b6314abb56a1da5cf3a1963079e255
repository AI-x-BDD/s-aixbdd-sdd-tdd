# 四子棋線上雙人對戰測試候選情境

來源均相對於專案。A 為小明、B 為小華、C 為房外訪客，各持不同分頁憑證。時間採 UTC，t=0 為 2026-12-13T00:00:00Z。下表先列完整候選情境，再供測試規劃合併。記號 `S` 為同房 `POST /sync`，`R` 為 `OnlineRoomStore.savedGame`，`M` 為 `OnlineRoomStore.members`，`L` 為 `GET /messages`，路徑前綴見 `specs/001-connect-four-online/contracts/openapi.yaml`。

## 候選情境及可觀察結果

| 情境 | 前提、輸入與第一觀測 | 應看到的效果和候選邊界 | 來源 |
| --- | --- | --- | --- |
| 建房及重送 | 空庫，A 建房「小明」，原操作重送 | 201、房碼、原席位、原收據與唯一房間。HTTP create、Service.create、Store.registerRoom；Store.createRoom 可建資料，沒有收據身分等價證據。M 能核對席位 | FR-001、015、016；合約 createRoom；D1 |
| 同憑證同鍵跨房競爭 | C 對兩個有空席的房同時送同一 operationId | 只有一個 201，另一個 409 OPERATION_CONFLICT，敗方房無 C；HTTP join、Service.join、Store.joinRoom，M 觀察兩房 | FR-016；合約通則；D1 收據唯一鍵 |
| 搶末席 | A 在等候房，B 與 C 同時加入末席 | 一個 201、一個 409 ROOM_FULL；M 恰有兩位成員。HTTP、Service.join、Store.joinRoom；addMember 可造席位，沒有同指令約束證據 | FR-002、016；joinRoom；D1 |
| 入房重送 | B 已獲末席，以原憑證原操作重送 | 201 和原收據，沒有第三席。HTTP、Service.join、Store.joinRoom，先讀 M | FR-016；joinRoom |
| 不存在／失效房碼 | C 使用從未分配的房碼；或最後成員離開後的原房碼 | 404 ROOM_NOT_FOUND 與 UI 失效提示。HTTP join／Service.join／Store.joinRoom；S 不等價 | FR-002、007；joinRoom；UI §4 |
| 滿席無權取得原座位 | C 持房碼、兩席仍在 | 409、拒絕加入；無權同步 403 ROOM_FORBIDDEN。HTTP join、S；M 核對舊席 | FR-002、011、016；合約 joinRoom、syncRoom |
| 準備與啟動 | 等候房中 A 先準備，再同時重送 A 與提交 B 準備，或兩席重疊首次準備 | 單席準備時 game=null；兩席後空盤、先手來自兩席、唯一 game.id；交換先手選擇另跑。HTTP、Service.ready、Store.ready，R、M；createGame 只建立資料 | FR-003、016；markReady；D2 |
| 等候房離席清準備 | A 準備，B 離開，再由 C 補位 | 離開後 M 看到 B 不在且 A 未準備，重送同收據、room=null，C 佔空席。HTTP、Service.leave、Store.leave；S 可取對外狀態 | FR-007、016；leaveRoom |
| 重力與換手 | 空盤 A 第 1 手第 1 欄、B 第 2 手同欄 | 落最下兩格，兩頁棋盤及手數一致，權限隨回合切換。HTTP、Service.play、Store.play、Domain.play；addMove 只保存資料；R／moves 先讀保存效果 | FR-004、005；playMove；D2 |
| 落子重送與競爭 | 當前 A 同時送同一手、同一鍵；另案同手不同鍵同時送 | 同鍵兩份原收據，只一顆與一次換手；不同鍵一成功一 STALE_TURN/WRONG_TURN 依適用分支。R／moves，HTTP、Service.play、Store.play；Domain.play 不含收據交易 | FR-005、016、SC-003；playMove；D2 |
| 落子拒絕 | 固定時間 A 為當前席，比較錯席、舊手／棋局、第 0 或 8 欄、欄 3 六顆，第七顆、已終局、房外 | 逐個隔離違規前提，對應合約拒絕；立即讀 R 及合資格快照，已確認棋步維持。HTTP、Service.play、Store.play、Domain.play；S 可刷新在線或裁定，不能取代首讀 | FR-005、016；playMove |
| 終局類型 | 直、橫、兩斜向、42 手無連四、42 手同時連四；以合法棋序觸發末手 | 連四或和局，勝方或空，R 持久化，後續 UI 鎖盤；Studio 以真雙頁完成直連四。HTTP、Service.play、Store.play、Domain.play；resign、finish 為不同操作 | FR-006、SC-001；playMove；D2；UI §4 |
| 晚到狀態 | 同房先收較新快照再收較低 revision，另給較高 revision 的別房快照 | 現有棋盤、手數、回合不變；F2 應用回應邊界及雙頁可觀測；HTTP 單次回應只能產生資料 | FR-004；合約通則；UI §3.4 |
| 2 秒同步 | 兩個已連線前景頁，本機無額外網路延遲，真落子成功後開始量測 | 2 秒內對手頁已渲染棋子及新回合；F2 真雙頁。HTTP、Clock 及前端單元無法替代實際畫面延遲 | NFR-001、SC-002；research §2、4 |
| 舊模式與外觀 | 從模式選單各進入同機、人機、線上；線上檢查色與字體 | 同機輪替、人機電腦走棋、線上指定樣式；F1／F2。既有 AI 細節無可執行來源 | FR-017、018；UI §2、§4；research §1 |
| 5 秒暫離 | A 最後 t=0，B 持續同步，B 為當前者，分別在 4.999999、5、5.000001 秒有效落子 | 界線前可落，等於或之後 GAME_PAUSED，棋步不變。HTTP play、Service.play、Store.play；S、Store.sync、assessRooms 均可先更新暫離，不是落子；Domain.evaluate 只算結果 | FR-005、009、010；playMove、syncRoom；D3 |
| 未到期返回 | A t=0，B t=26，A t=29.999999 以原憑證 S；另一執行個體同庫重啟 | 原盤、原位、原回合，恢復 playing，M 只刷新 A；HTTP sync、Service.sync、Store.sync；Domain.checkIn 只計算；其他命令不能代替 | FR-010、011、015、SC-004；syncRoom；research §3、4 |
| 普通認輸及重送 | playing A 離開；另案 paused 且均未到期 | 200 及原收據，保存 B 勝；重送 room=null，結果不改。HTTP leave、Service.leave、Store.leave；Domain.resign 不驗授權與存檔；R 之外避免 S 或排程掩蓋 | FR-008、016；leaveRoom；D2 |
| 一席到期、對手在線 | A t=0、B t=26，t=30 或延至 t=57 首次處理 | 在 t=30 已生效的 timeout，B 獲勝，延遲不可改為 void。按發起者分開比對 A 到期、B 在線且輪到 B 的落子／離開／發訊／同步及 A 原操作重播；R、M 首讀。HTTP、同義 Service／Store 僅限已宣告方法；assessRooms 可獨立先落實相同裁定 | FR-005、008、010、016；合約通則；D2、D3 |
| 一席到期、對手也暫離 | A t=0、B t=4，t=30 查看；B 分別在 t=33 同步、t=33 直接離開、t=34 不返回 | t=30 paused；B 返回則 B timeout 勝；B 直接離開則 A resignation 勝且 B 不續期；兩席都到期則 void。A 到期後的新命令拒絕，原成功重播受限。B 發訊可仍具資格但不構成返回；B 合法行棋輸入因 paused 拒絕。HTTP、相應的 Service／Store、R／M；Domain 只證運算 | FR-008、009、010、013、016；leaveRoom、syncRoom、messages；D2、D3 |
| 終局鎖定 | 已公開裁定，再由有資格席位離開或原成員同步、到期或重播 | 原結果與勝方維持。HTTP、相應的 Service／Store；R 首讀；assessRooms 是另一可能寫入者 | FR-006、008、010、016；合約通則、leaveRoom |
| 聊天順序／恢復 | A「你好」後 B「收到」，重整及同庫重啟；兩個獨立合法發訊並行 | 有權兩頁順序、暱稱、原字串一致；並行有不同遞增序號，按保存順序；盤面回合不動。HTTP POST、L、F4；尚無有據的聊天 Service／Store | FR-012、015、016、SC-004、005；messages；D4 |
| 聊天字數和文字 | 兩空格、99／100／101 個「😀」，另送 `<b>將軍</b>` | 空白／過長拒絕且不追加，99／100 原文，標記按字面顯示。HTTP POST、L、F4 | FR-013、014；messages；UI §5 |
| 房外與到期聊天 | C 只知房碼；A 到期前本人已發「你好」；B 已發「收到」 | C 新讀寫拒絕且無內容；A 到期讀拒絕、新傳拒絕、S／重播 room.messages=[]；原發訊成功重播回原 HTTP 與含原文的收據，B 清單僅保有各一筆。R、M 核對裁定、時鐘，L 僅證聊天。聊天 POST 目前唯一有契約的命令 | FR-010、012、013、016；合約通則、sync、messages |
| 未回應／部分寫入 | 首次已提交但回應遺失後重送；另一路在受控資料存取錯誤後重試 | 原成功收據、不重作；未提交者不得留下部分房間、落子、訊息或裁定。HTTP、Store 原子命令；排程交易先用 R/M 讀，故障點及寫入歸因需要控制證據 | FR-015、016；plan B3；research §3、D1–D4 |

候選範圍依 `specs/001-connect-four-online/spec.md`、`plan.md`、`research.md` §1–4、`techstack.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`。參考宣告在 `reference/connect-four/backend`。公開讀取摘錄只查已存結果；實際交易等價、時鐘接線、排程隔離尚未執行證實。
