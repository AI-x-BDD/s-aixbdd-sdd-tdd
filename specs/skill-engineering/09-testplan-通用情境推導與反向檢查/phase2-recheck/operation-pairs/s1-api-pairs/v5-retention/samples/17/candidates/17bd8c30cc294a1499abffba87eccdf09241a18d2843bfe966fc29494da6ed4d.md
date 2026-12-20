# 四子棋線上雙人對戰｜情境候選

停在 testplan Phase 2 步驟 5 的候選推導。各列為可觀察情境，尚待合併、選定測試層級及比較可重現性。專案根為同層的 `project/`。

## 依據與語意檢查

- 需求、情境、成功條件：[規格](project/specs/001-connect-four-online/spec.md)。下文「US1-4」表示 US1 的第 4 個驗收情境。「跨故事 1、2」表示 FR-015、FR-016 的跨故事驗收情境。
- 介面編號、定時評估及重試責任：[系統分析](project/specs/001-connect-four-online/plan.md)。HTTP 路由、狀態碼、錯誤碼、回應時點：[OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml)。持久化與約束：[資料模型](project/specs/001-connect-four-online/data/data-model.dbml)。畫面入口及狀態：[UI 規劃](project/specs/001-connect-four-online/ui/plan.md)。
- 公開邊界、環境與能力證據：[研究 §1–4](project/specs/001-connect-four-online/research.md)、[技術堆疊](project/specs/001-connect-four-online/techstack.md)、[測試計劃格式規範 Rule 1–8](project/.agents/skills/testplan/rules/測試計劃-格式規範.md)。參考宣告與設計合約提供待驗證的入口。實際接線、無背景程序的隔離方式和失敗注入能力均待查證。
- 30 秒處理依 OpenAPI `info.description`、`playMove`、`syncRoom`、`leaveRoom`、`sendMessage` 與 FR-010。截止已生效，受影響的命令回應前須保存適用的等待或唯一裁定。落子遭拒保留原棋盤和手數，結果可能因獨立的截止規則改變。同步依到達前的時間判資格，只有未到期原身分的同步可確認在線。離房依適用裁定處理，已裁定時可用的離房動作僅釋位。聊天依資格與合法內容處理，既有棋步不變。具體中文文案依 UI 規劃，合約只提供代碼處使用代碼或斷言拒絕行為。
- 首次持久化觀測與畫面觀測各有用途。保存結果優先考察 `savedGame`、`moves`、`members`，訊息可考察具資格原席位的 `GET …/messages`。可寫入的同步、其他命令、前景輪詢與定時評估可能補寫結果。確認首次讀取和寫入歸因須另有時間順序或隔離證據。

## 共用前提與輸入

- 獨立分頁與 Bearer 分別為 A 小明、B 小華、C 小美及 D 第四位訪客。房碼、房間 ID、座位 ID、棋局 ID 均取自成功回應。每個新操作使用新 UUID，重送沿用同一 UUID 與請求。無效房碼用長度合法且已確認未分配的值，閉房碼則取自剛關閉的房。
- 等候房透過 B1 建立，A 邀請 B 加入。開局由雙方準備完成。時間候選用單一隔離 MySQL 8.4 環境，保留同一資料庫的重啟另有標明。固定先手的候選先由可控先手來源取得 A，或依實際 `firstMemberId` 指派 A。短程情境保持雙方在線，另行指定時間的候選依各列設定。
- `M(n,c)` 為 B2 以原座位 Bearer 送 `gameId`、`turnNumber=n`、`columnNumber=c` 及操作 UUID。時間候選為避免被輪次先拒絕，若目標操作者 A 則建立兩手盤 `1,2`、合法下一手 `M(3,1)`；若是 B，建立一手盤 `1`、合法下一手 `M(2,2)`。獨立錯誤另行指定。聊天在房內先留一則「先下了」，候選發送「好」。對局中任何生效的落子、離房及送訊均不續期。
- 勝負序列由先手起交替，數字為欄。直向 `1,2,1,2,1,2,1`。橫向 `7,3,6,3,5,2,4`。兩斜向分別為 `1,5,3,3,4,2,2,4,3,4,4` 及 `4,5,6,3,5,7,3,4,4,3,3`。
- 第 42 手滿盤和局序列 `7,3,3,3,5,7,7,7,7,1,1,4,5,3,2,3,1,6,7,6,2,4,4,4,4,6,5,2,2,1,4,2,1,1,3,5,2,5,6,6,6,5`。第 42 手滿盤兼連四序列 `1,4,2,1,7,1,6,2,2,5,5,2,4,2,3,5,7,3,1,6,6,1,3,3,5,4,6,6,6,2,5,4,1,4,7,7,3,7,7,5,3,4`。兩列序列前 41 手均無連四且可按重力落子。

## 公開邊界索引

| 代號 | 候選入口及作用 | 證據與能力界線 |
| --- | --- | --- |
| F1 | 模式、建房、加入、準備、等候頁離開 | UI §3–5。可觀察雙頁與提示，同步輪詢可另寫，有畫面無法直接證明提交來源。 |
| F2 | 欄按鈕、鍵盤、雙頁盤面與回合、終局、前端接收同步狀態 | UI §3–5、研究 §2、4。Node 前端狀態邊界待建，現有資料無具名匯出。可考察晚到回應，普通畫面無逾期後強制送棋的公開操作。 |
| F3 | 離開確認、分頁隔離連線及重整、續局與裁定提示 | UI O3、§4–5。原頁重整會觸發同步。房外頁本身無成員操作入口。 |
| F4 | 房內讀寫、錯誤、字數、文字節點 | UI O4、§4–5。資格不符時 UI 可擋送出，無法用畫面代替伺服器拒絕驗證。 |
| B1 | `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST …/{roomId}/ready`；候選服務 `OnlineRoomService.create/join/ready` | OpenAPI、研究 §3 及服務宣告。服務保留 authorization 參數，實際授權及提交待查；無 HTTP 傳輸。 |
| B2 | `POST …/{roomId}/moves`；候選服務 `OnlineRoomService.play` | OpenAPI、研究 §3 及服務宣告。可送出前端已停用的請求。服務公開參數含 authorization、棋局、手數及欄。 |
| B3 同步 | `POST …/{roomId}/sync`、`OnlineRoomService.sync`、`OnlineRoomStore.sync(roomId, tokenHash, Clock)` | OpenAPI、研究 §2–4 及參考宣告。均為可能寫入的同步候選，不能用來證明先前已保存。Store 使用已解析身分雜湊。 |
| B3 離開 | `POST …/{roomId}/leave`、`OnlineRoomService.leave`、`OnlineRoomStore.leave(roomId, tokenHash, operationId, requestHash, Clock)` | OpenAPI、研究 §3 及參考宣告。Store 候選涵蓋資料層提交及成員路徑，Bearer 傳輸與服務解析另有邊界。 |
| B3 定時／D3 | online 排程經 `rooms.assessRooms()` 呼叫的路徑；直接 `OnlineRoomStore.assessRooms(Clock)` | plan.md、研究 §3、排程與 Store 宣告。直接 Store 可評估及提交，不驗排程接線；排程類別及方法非公開，不當直接測試入口。兩者是定時目標的候選，也是互動命令的獨立寫入者。 |
| B4 | `POST …/{roomId}/messages` 為送出；`GET …/{roomId}/messages` 為唯讀 | OpenAPI、UI O4。參考服務與 Store 未提供具名聊天公開方法。GET 不更新在線，外人讀取不得含訊息。 |
| D1 | `OnlineRoomStore.registerRoom/joinRoom/ready/leave` 執行交易；`createRoom/addMember` 建資料；`members` 唯讀 | 研究 §3、資料模型 D1、參考 Store。低階建資料能力不自動涵蓋原角色、收據或正式准入流程。 |
| D2 | `OnlineRoomStore.play/leave/sync/assessRooms` 可能提交；`moves(gameId)`、`savedGame(roomId)` 唯讀；`createGame/addMove` 建資料 | 研究 §3、資料模型 D2、Store 宣告與 SELECT 摘錄。單筆建資料方法不證明命令有經過授權、期限、終局或收據規則。 |
| D3 讀取 | `OnlineRoomStore.members(roomId)` 的 `lastSeenAt`，以及 `savedGame`／`moves` | 研究 §3、資料模型 D3、SELECT 摘錄。只讀保存值，主動離開後 `members` 不回舊席，亦未證實有唯讀公開方法可取已保存的房間 `status` 或 `revision`。 |
| D4 | 房內 B4 GET 或同步快照內的訊息 | 資料模型 D4、OpenAPI。前者只讀訊息，後者會從同步路徑評估時間。 |
| 領域公開方法 | `OnlineRoom.play/resign/evaluate/checkIn/finish/snapshot`、`away/expired` | 研究 §3 及領域宣告。對應 B2、B3 的規則候選。可測規則或記憶體狀態。無 Bearer、HTTP、MySQL 交易或送訊效果；`finish` 直接設結果，無法替代玩家動作。 |

可控制環境的參考見 [OnlineTestEnvironment](project/reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java)、[Store 宣告及查詢](project/reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt)、[服務宣告](project/reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java.txt)、[領域宣告](project/reference/connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java.txt) 及 [定時處理](project/reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java)。參考環境提供 (connect_four_test)、Clock 推進、先手來源、獨立 JDBC 連線、同一容器重開 HTTP。HTTP 啟動採 online profile，參考排程使用該 profile。只凍結 Clock 仍可能讓排程或第二頁先處理同一時點。直接建 Store 有 JDBC 入口。直接建 Service 的建構資訊不完整，未證實有保留完整授權和同一交易、且可獨立於排程啟動的工廠。

## US1 房間、開局與對局

| 候選 | 依據 | 前提與操作 | 可觀察結果 | 候選邊界 |
| --- | --- | --- | --- | --- |
| A01 建房 | FR-001、US1-1 | A 在「線上雙人」以小明建房 | 201，系統房碼、唯一 A 席，等候加入 | F1；B1 create；D1 registerRoom、members |
| A02 加入 | FR-001、US1-1 | 一席房，B 用 A 的房碼和小華加入 | 201，雙方同房，各自 ID 及相異座位 | F1；B1 join；D1 joinRoom、members |
| A03 房滿 | FR-002、US1-2 | 雙人仍在等候，C 入房 | 409 `ROOM_FULL`，原雙席 | F1；B1 join；D1 joinRoom、members |
| A04 未存在房碼 | FR-002、US1-2 | C 以格式合法的未分配碼加入 | 404 `ROOM_NOT_FOUND` | F1；B1 join；D1 joinRoom |
| A05 關閉房碼 | FR-002、FR-007、US1-2/7 | 一席房 A 離開後，B 以原房碼入房 | 離開成功，舊碼 404 `ROOM_NOT_FOUND`，無新席位 | F1、F3；B3 leave；B1 join；D1 leave、joinRoom、members |
| A06 最後一席競爭 | FR-002、FR-016、跨故事 2 | 一席房，B、C 以各自身分與不同 UUID 爭最後一席 | 恰一人 201，另一人 409 `ROOM_FULL`；總計兩席 | B1 join；D1 joinRoom、members；F1 顯示 |
| A07 同憑證新加入操作 | FR-016；join | B 已加入，仍在等候，用新 UUID 再送同房加入 | 拒絕再次佔位，原席與準備狀態保留 | B1 join；D1 joinRoom、members |
| A08 建房成功遺失回應 | FR-016；create | A 送建房成功後失去回應，重送原 UUID；另比較同 UUID 兩次重疊 | 皆取首次房及席的原收據，無第二房 | B1 create；D1 registerRoom，收據唯一性 |
| A09 加入重送 | FR-016；join | B 首次加入成功，重送相同操作；另比較原請求重疊 | 原 201 與原收據、原席；不再占座 | B1 join；D1 joinRoom、members |
| A10 暱稱缺少 | FR-001；UI §5 | 空字串／兩個空格，各自嘗試建房；加入固定有效碼而暱稱缺少 | 不建立或占席。畫面提示「請輸入暱稱」 | F1；B1 create/join；D1 members |
| A11 房碼缺少 | FR-001；UI §5 | B 暱稱有效，空房碼加入 | 拒絕，畫面提示「請輸入房碼」 | F1；B1 join |
| A12 第一人準備 | FR-003、US1-3 | 等候雙席，A 準備 | 只有 A ready，房仍等候，無棋局 | F1；B1 ready；D1 ready、members；D2 savedGame |
| A13 第二人準備 | FR-003、US1-3 | A 已準備，B 準備 | 一局 6×7 全空、0 手，雙方同局同先手 | F1/F2；B1 ready；D1 ready；D2 savedGame |
| A14 準備同時到達 | FR-003、FR-016、US1-3 | 雙方未準備，同時各送一個準備 | 成功只建一局，兩席 ready，雙方同一盤 | B1 ready；D1 ready、members；D2 savedGame |
| A15 末席準備原操作重送 | FR-003、FR-016、US1-3 | A 已準備；B 同一準備重疊或成功後重送 | 原操作收據與同一棋局 | F1；B1 ready；D1 ready；D2 savedGame |
| A16 開局後再準備 | FR-003；ready | 已有一手，原會員用新 UUID 準備 | 棋局 ID、先手、盤面與手數保留，沒有第二局 | B1 ready；D1 ready；D2 savedGame、moves |
| A17 等候房離開清準備 | FR-007、US1-7 | A 已準備，B 尚未準備且主動離開 | A 保有原房，ready 清空，B 釋位 | F1/F3；B3 leave；D1 leave、members |
| A18 新人補位及重備 | FR-007、FR-003、US1-7 | A 已準備後 B 離開，C 入房並準備 | C 得 B 釋出的色位但有自己的 ID；A 重新準備前無棋局 | F1；B1 join/ready；D1 joinRoom/ready/members；D2 savedGame |
| A19 等候離開重送 | FR-007、FR-016、跨故事 2 | B 離開，C 補位；B 重送離開 | 原收據，`room=null`，C 席未被釋出 | B3 leave；D1 leave、members；F1 保留新座位 |
| A20 準備先於離開 | FR-003、FR-007、FR-008、FR-016 | A 已準備，B 最後準備先提交；B 再離開 | 開出的唯一棋局保留，以認輸終局，A 勝 | B1 ready、B3 leave；D1 ready/leave；D2 savedGame |
| A21 離開先於準備 | FR-003、FR-007、FR-016 | 同一前提，B 離開先提交；B 再送準備 | 無棋局、A 準備清空，舊席準備遭拒 | B3 leave、B1 ready；D1 leave/ready/members；D2 savedGame |
| A22 合法落子與重力 | FR-004、FR-005、US1-4 | 開局 A 下 `M(1,3)`；B 再下 `M(2,3)` | 同欄底起第 1、2 列，手數逐一增加；先 A 後 B，之後 A 回合 | F2；B2 play；D2 play、moves、savedGame；領域 play |
| A23 另一方控制停用 | FR-004、US1-4 | 輪 A；B 頁觀看欄控制 | A 可選未滿欄，B 顯示「等待對手落子」並停用欄 | F2；B3 同步作快照來源 |
| A24 舊快照晚到 | FR-004、US1-4 | 延後同房 revision 8，先套用含新手的 9，再交付 8 | 保留 9 的盤、手數、回合及可落欄 | F2 狀態／瀏覽器；B3 sync 提供快照並可能另寫 |
| A25 他房快照晚到 | FR-004；UI §3.4 | 目前顯示新房；交付舊房的晚到回應 | 當前房 ID、盤、手數和回合保留 | F2 狀態／瀏覽器；B3 sync |
| A26 等待落子確認 | FR-004、FR-016；UI §4 | A 頁送合法一手，確認回應暫未送達 | 「確認落子中…」，原盤和手數保留，欄停用至確認 | F2；B2 play；B3 sync 可能先送達已提交版本 |
| A27 錯玩家 | FR-005、US1-5 | A 回合，B 以正確局、手、欄送棋 | 409 `WRONG_TURN`，原棋步、手數、結果 | F2；B2 play；D2 play/moves/savedGame；領域 play |
| A28 舊手數 | FR-005、US1-5 | A/B 先下兩手，輪 A；A 送手數 1、空欄 | 409 `STALE_TURN`，原兩手及結果 | F2；B2 play；D2 play/moves/savedGame；領域 play |
| A29 未到的手數 | FR-005、US1-5 | A 首手時送手數 2、空欄 | 409 `STALE_TURN`，仍為空盤 | B2 play；D2 play/moves/savedGame；領域 play |
| A30 錯棋局 | FR-005；play | 同一原會員、正確手數與欄，提供另一新房的棋局 ID | 409 `STALE_TURN`，原房盤與手數不變 | B2 play；D2 play/moves/savedGame |
| A31 欄下界外 | FR-005、US1-5 | 正確玩家首手送第 0 欄 | 400 `INVALID_COLUMN`，盤空、0 手、結果不變 | B2 play；D2 moves/savedGame；領域 play |
| A32 欄上界外 | FR-005、US1-5 | 正確玩家首手送第 8 欄 | 400 `INVALID_COLUMN`，盤空、0 手、結果不變 | B2 play；D2 moves/savedGame；領域 play |
| A33 第 1 欄 | FR-005 | A 首手送第 1 欄 | 底列第 1 欄一棋，1 手 | F2；B2 play；D2 play/moves；領域 play |
| A34 第 7 欄 | FR-005 | A 首手送第 7 欄 | 底列第 7 欄一棋，1 手 | F2；B2 play；D2 play/moves；領域 play |
| A35 第 6 顆可落 | FR-005 | A/B 輪流下欄 3 共五手；B 下第 6 手同欄 | 第 6 列落棋，該欄恰滿，繼續對局 | F2；B2 play；D2 play/moves；領域 play |
| A36 第 7 顆拒絕 | FR-005、US1-5 | 欄 3 已交替下六手，A 送第 7 手同欄 | 409 `COLUMN_FULL`，該欄仍六顆，整盤/手數/結果不變 | F2；B2 play；D2 play/moves/savedGame；領域 play |
| A37 未開局落子 | FR-005；play | 原會員在等候房，以格式合法的棋局 UUID 送棋 | 拒絕，仍無原房棋局或棋步 | F2 等候；B2 play；D2 savedGame |
| A38 終局後落子 | FR-005、FR-006、US1-5/6 | 直連四後，有效會員用新 UUID 送第 8 手至空欄 | 409 `GAME_FINISHED`；7 手、盤與勝方保持 | F2；B2 play；D2 play/moves/savedGame；領域 play |
| A39 終局直連四及完整旅程 | FR-001、003、004、006、SC-001、US1-1/3/4/6 | 兩頁建房、入房、準備，交替下直向序列 | 同房同局，前六手進行中，第七手 A 勝，兩頁鎖盤 | F1/F2；B1、B2、B3 sync；D2 play/savedGame；領域 play |
| A40 橫連四 | FR-006、US1-6 | 重播橫向序列 | 7 手 `connect_four`，先手勝 | F2；B2 play；D2 savedGame；領域 play |
| A41 上斜連四 | FR-006、US1-6 | 重播第一條斜序列 | 11 手 `connect_four`，先手勝 | F2；B2 play；D2 savedGame；領域 play |
| A42 下斜連四 | FR-006、US1-6 | 重播第二條斜序列 | 11 手 `connect_four`，先手勝 | F2；B2 play；D2 savedGame；領域 play |
| A43 第 41 手未滿 | FR-006、US1-6 | 和局序列只送前 41 手 | 41 手、`in_progress`、沒有勝方 | F2；B2 play；D2 savedGame；領域 play |
| A44 第 42 手和局 | FR-006、US1-6 | 完成無連四滿盤序列 | 42 手、`draw`、無勝方，雙頁鎖盤 | F2；B2 play；D2 savedGame；領域 play |
| A45 第 42 手勝出 | FR-006、US1-6 | 完成滿盤兼連四序列 | 42 手、`connect_four`、後手勝 | F2；B2 play；D2 savedGame；領域 play |
| A46 同一手並送 | FR-016、SC-003、跨故事 2 | A 同時送兩份相同首手與 UUID | 原收據相同，盤只一棋且只換手一次 | F2；B2 play；D2 play/moves/savedGame |
| A47 兩份新操作搶同一手 | FR-005、FR-016、跨故事 2 | 同一 A 用兩個 UUID、兩個空欄並送首手 | 只有一個合法棋步，另一請求遭拒，盤僅保留勝出操作的落點 | B2 play；D2 play/moves/savedGame |
| A48 成功棋步回應遺失 | FR-015、FR-016、跨故事 2 | A 首手提交且回應遺失，B 確認第二手後 A 重送首手 | 原首手收據，當前快照已有兩手，無額外棋步 | B2 play；D2 play/moves/savedGame；F2 保留較新狀態 |
| A49 終局棋步重送 | FR-006、FR-016 | A 第七手直連四後原操作重送 | 原棋步與勝方收據，唯一終局 | B2 play；D2 play/moves/savedGame |
| A50 同機雙人 | FR-017、US1-8 | 選「同機雙人」；重播直向序列 | 紅黃輪替，合法落點、連四停止，可回選單 | F1/F2 |
| A51 人機對戰 | FR-017、US1-8 | 選「人機對戰」；玩家先下合法欄 | 玩家與電腦席位都有合法走棋，電腦走時暫停輸入，可回選單。既有策略細節待依原模式實作查證 | F1/F2 |
| A52 線上介面 | FR-018、US1-8；UI §2 | 進入線上房並開局，兩邊落棋 | 背景 #0B1630、棋色 #F76472／#FFD15C、系統 sans-serif 字體、可聚焦欄及可讀座位名稱 | F1/F2 |
| A53 本機可見同步 | FR-004、NFR-001、SC-002、US1-4 | 兩前景獨立頁同連線，無額外網路延遲；A 送確認成功的合法一手 | 自落子確認成功到 B 看見該棋與新回合 ≤2 秒 | F2 可見結果；B2 確認起點；B3 每秒同步 |

## US2 續局、離開及截止

以下固定 A 的最後確認在線為 UTC `2026-12-13T00:00:00Z`（T0）。每列開新房重建相同狀態，B 的最後確認時間透過指定時點的合法同步建立。跨門檻之際須比較首次處理，不能把定時處理已完成的房間拿來代替。下表「不續期」指目標動作未更新已存在的時間，合法離開仍釋位。曾保存的棋局、手數、棋步與訊息以透過原操作完成的狀態為基準。

| 候選 | 依據 | 前提與操作 | 可觀察結果 | 候選邊界 |
| --- | --- | --- | --- | --- |
| R01 5 秒前 | FR-009、US2-2 | B 於 T0+4 秒同步保持在線；T0+4.999999 秒，B 輪到且送合法落子 | 可行棋，棋步成立；A 未達 away；落子不續期 | F2/F3；B2 play；D2 play/moves；D3 members；領域 away/evaluate |
| R02 正好 5 秒 | FR-009、US2-2 | 同前提，不先同步，B 於 T0+5 秒送合法落子 | 409 `GAME_PAUSED`；棋步、手數、進行中結果保留。F3 顯示「等待重連」 | F2/F3；B2 play；D2 moves/savedGame；B3 sync/定時可先暫停；領域 evaluate |
| R03 5 秒後 | FR-009、US2-2 | 同前提，B 於 T0+5.000001 秒送合法落子 | 暫停、拒絕落子，盤不變 | F2/F3；B2 play；D2 play/moves；B3 sync/定時；領域 evaluate |
| R04 5 秒自主暫停 | FR-009；plan B3 | A 已達 5 秒、B 在線，無人請求，觸發定時評估 | 房暫停、棋局未終止；下次取得的畫面應鎖盤。後續同步可自行暫停，需獨立證明保存狀態或順序 | B3 定時／D3 assessRooms；F3；B3 sync 是後續可能寫入者 |
| R05 在線主動認輸 | FR-008、US2-1 | 雙方在線有一棋，A 確認離房 | 保存 `resignation`、B 勝、棋步保留，B 頁鎖盤 | F3；B3 leave；D2 leave/savedGame/moves；領域 resign |
| R06 暫離者主動認輸 | FR-008、FR-010；leave | B 在線，A 已離線 5 秒以上未滿 30 秒，A 原 Bearer 直接離開 | A 仍具資格，認輸、B 勝；A 沒有因離開更新時間 | B3 leave；D2 leave/savedGame/moves；領域 resign；F3 顯示 |
| R07 在線者離開暫停房 | FR-008、FR-010；leave | A away 未到期，B 在線，B 先離開 | B 認輸、A 勝，保留盤 | F3；B3 leave；D2 leave/savedGame；領域 resign |
| R08 現有終局後離房 | FR-008、FR-016；leave | A 已連四獲勝，A 或 B 分別於新房試驗離開 | 離開成功，原勝方與終局保留 | F3；B3 leave；D2 leave/savedGame；D3 members |
| R09 續局完整旅程 | FR-009、010、011、015、SC-004、US2-2/3、跨故事 1 | 兩個獨立頁另建棋局，先下一手。隔離 A 的連線，保持 B 在線，至 5 秒觀察，30 秒前在原頁重整 | B 保留盤面並等候；A 回原房原席，恢復一手盤和原輪次，原訊息仍在（預置訊息時） | F2/F3/F4；B3 sync；D2 savedGame；D3 members；D4 GET。前景輪詢也是評估者 |
| R10 30 秒前最後可回 | FR-010、FR-011、US2-3 | B 維持在線，A 在 T0+29.999999 秒同步 | A 原席恢復，更新 A 時間並復局，B 時間、棋步不變 | F3；B3 sync 各層；D3 members；D2 savedGame；領域 checkIn |
| R11 原身分重啟回房 | FR-010、011、015、SC-004、US2-3 | 確認一手與兩訊息；停 HTTP 保留資料庫，A/B 仍具資格時重啟並同步 | 原房與席、同局、一手盤與手數、輪次及訊息順序 | F3/F4；B3 sync；D2 savedGame/moves；D3 members；D4 GET |
| R12 重啟不刷新時間 | FR-010、011、015、US2-3/4 | A 最後在線 T0；服務在跨 30 秒時重啟，B 仍有期限 | A 仍到期，不能續期或恢復原回合；依 B 狀態作適用裁定 | B3 sync/定時；D2 savedGame；D3 members；F3 |
| R13 保留已確認終局跨重啟 | FR-015、016、跨故事 1 | 已確認棋局結果、盤、一則訊息，重開 HTTP 以原身分回讀 | 同一棋局 ID、棋步順序、結果與勝方、訊息原值 | F2/F3/F4；B3 sync；D2 savedGame/moves；D4 GET |
| R14 房碼不能接管 | FR-011、US2-3 | A 暫離，C 只有房碼與自己 Bearer，嘗試加入及同步原房 | 無 A 席位，無房內狀態；A 仍可原身分續局 | F1/F3；B1 join；B3 sync；D1 joinRoom/members；D3 members |
| R15 舊身分主動離開後回房 | FR-011；sync、資料模型 D3 | A 已確認離開並釋位，A 原 Bearer 同步 | 403 `ROOM_FORBIDDEN`，舊席不復活 | F3；B3 sync；D1/D3 members |
| R16 雙人皆 away，其中一人先回 | FR-009、010、US2-3 | 兩人皆達 5 秒未達 30 秒，A 先同步，B 仍 away | A 時間更新，房仍暫停、原棋步保留。B 隨後於期限內同步才恢復 | F3；B3 sync 各層；D3 members；領域 checkIn |
| R17 未滿 30 秒離房先取得終局 | FR-008、010、016 | A away 未到期，A 於 T0+29.999999 秒成功離開；再推到 30 秒及觸發評估 | 保留先提交的 `resignation` 與 B 勝 | B3 leave／定時／sync；D2 savedGame；領域 resign/evaluate；F3 |
| R18 落子先於暫離 | FR-005、009、016 | B 於 A 達 5 秒前送合法落子且提交；再到 5 秒評估 | 暫停時已包含該手，原已確認棋步不回退 | B2 play、B3 定時/sync；D2 play/moves/savedGame；F2/F3 |
| R19 連四先於離開 | FR-006、008、016 | A 有第七手直連四可下；A 先確認落子，仍有資格的 B 接著離開 | 終局一直為 `connect_four`、A 勝、7 手 | B2 play、B3 leave；D2 savedGame；F2/F3 |
| R20 離開先於勝手 | FR-006、008、016 | 同盤，B 先離開，A 再送原可連四的一手 | `resignation`、A 勝，仍 6 手，落子拒絕 | B3 leave、B2 play；D2 savedGame/moves；F2/F3 |
| R21 合法落子未確認在線 | FR-010 | 雙方在線且 B 合法落子；保存前後比對 B 的時間 | 棋步提交，B 時間保持原值 | B2 play／D2 play；D3 members；B3 sync/定時屬干擾 |
| R22 暫停前的合法聊天未續期 | FR-010、012 | A 已 away 未到期、B 在線；A 直接發送「好」 | 聊天成功，仍等待重連，A 原時間及棋步不變 | B4 send/list；D3 members；D2 savedGame；B3 同步/定時屬干擾 |
| R23 關鍵同步在截止前 | FR-010、016 | B 在線；原 A 在 29.999999 秒先同步完成，才觸發 30 秒評估（依舊 T0 計） | 以 A 已更新的時間評估，原棋局未逾期 | B3 sync 各層、定時；D3 members；D2 savedGame；領域 checkIn/evaluate |
| R24 合法等待時唯讀訊息不續期 | FR-010、012；listMessages | A 5 至 30 秒、仍有會籍，A 唯讀 GET 訊息後在截止時同步 | GET 有原訊息，A 時間保持，後續同步仍按原截止 | B4 list；D3 members；B3 sync 會自行評估 |

### 30 秒截止與互動操作

以 FR-008～011、015、016、US2-2/3/4、跨故事 1/2、OpenAPI 概要與相關動作、資料模型 D1～D4、plan B3 為各列依據。「逾時 B 勝」表示 `timeout`、勝方 B；「作廢」表示 `void`、勝方空。各列保留既有棋步與手數。非同步操作不更新既有的最後在線時間。可能先寫入的來源包含排程、原頁輪詢、第二頁同步、其他落子、離房和發訊請求。這些操作均應和目標操作及首次唯讀通道分開辨識。`OnlineRoom.evaluate/checkIn` 能演算期限與結果，持久化證據仍需從房間交易取得。

| 候選 | 固定前提與時點 | 目標操作 | 回應及首次保存的可觀察結果 | 執行候選；唯讀候選 |
| --- | --- | --- | --- | --- |
| E1-M-a | B 在線，B 最後同步於 T0+29 秒；T0+30 秒 時尚無前序處理 | A 發送原本合法的下一手 | 403 `RECONNECT_EXPIRED`，拒絕新增棋步；逾時 B 勝 | B2 HTTP／Service.play、D2 Store.play；F2 觀測；領域 play/evaluate 為部分效果；D2 savedGame/moves、D3 members |
| E1-M-b | B 在線，B 最後同步於 T0+29 秒；T0+30.000001 秒 時尚無前序處理 | A 發送原本合法的下一手 | 403 `RECONNECT_EXPIRED`，拒絕新增棋步；逾時 B 勝 | B2 HTTP／Service.play、D2 Store.play；F2 觀測；領域 play/evaluate 為部分效果；D2 savedGame/moves、D3 members |
| E1-S-a | B 在線，B 最後同步於 T0+29 秒；T0+30 秒 時尚無前序處理 | A 原分頁同步 | 200 只讀適用狀態、`canAct=false`，原到期時間不變；逾時 B 勝 | F3 重整或週期同步、B3 HTTP／Service.sync／Store.sync；領域 checkIn/evaluate 為部分效果；D2 savedGame、D3 members |
| E1-S-b | B 在線，B 最後同步於 T0+29 秒；T0+30.000001 秒 時尚無前序處理 | A 原分頁同步 | 200 只讀適用狀態、`canAct=false`，原到期時間不變；逾時 B 勝 | F3 重整或週期同步、B3 HTTP／Service.sync／Store.sync；領域 checkIn/evaluate 為部分效果；D2 savedGame、D3 members |
| E1-L-a | B 在線，B 最後同步於 T0+29 秒；T0+30 秒 時尚無前序處理 | A 送出新的離房操作 | 403 `RECONNECT_EXPIRED`，拒絕離房或認輸改判；逾時 B 勝 | F3 離房（可操作時）、B3 HTTP／Service.leave／Store.leave；領域 resign/evaluate 為部分效果；D2 savedGame、D3 members |
| E1-L-b | B 在線，B 最後同步於 T0+29 秒；T0+30.000001 秒 時尚無前序處理 | A 送出新的離房操作 | 403 `RECONNECT_EXPIRED`，拒絕離房或認輸改判；逾時 B 勝 | F3 離房（可操作時）、B3 HTTP／Service.leave／Store.leave；領域 resign/evaluate 為部分效果；D2 savedGame、D3 members |
| E1-C-a | B 在線，B 最後同步於 T0+29 秒；T0+30 秒 時尚無前序處理 | A 以新 UUID 發送「好」 | 403 `RECONNECT_EXPIRED`，拒絕新增訊息；逾時 B 勝 | F4 發送（可操作時）、B4 HTTP POST。聊天 Service 或 Store 的具名入口待建；B4 GET、D2 savedGame/moves、D3 members |
| E1-C-b | B 在線，B 最後同步於 T0+29 秒；T0+30.000001 秒 時尚無前序處理 | A 以新 UUID 發送「好」 | 403 `RECONNECT_EXPIRED`，拒絕新增訊息；逾時 B 勝 | F4 發送（可操作時）、B4 HTTP POST。聊天 Service 或 Store 的具名入口待建；B4 GET、D2 savedGame/moves、D3 members |
| E2-M-a | B 在線，B 最後同步於 T0+29 秒；T0+30 秒 時尚無前序處理 | B 發送原本合法的下一手 | 409 `GAME_FINISHED`；逾時 B 勝 | B2 HTTP／Service.play、D2 Store.play；F2 觀測；領域 play/evaluate 為部分效果；D2 savedGame/moves、D3 members |
| E2-M-b | B 在線，B 最後同步於 T0+29 秒；T0+30.000001 秒 時尚無前序處理 | B 發送原本合法的下一手 | 409 `GAME_FINISHED`；逾時 B 勝 | B2 HTTP／Service.play、D2 Store.play；F2 觀測；領域 play/evaluate 為部分效果；D2 savedGame/moves、D3 members |
| E2-S-a | B 在線，B 最後同步於 T0+29 秒；T0+30 秒 時尚無前序處理 | B 原分頁同步 | 200、B 依原身分確認在線，更新 B 時間；逾時 B 勝，A 時間不變 | F3 重整或週期同步、B3 HTTP／Service.sync／Store.sync；領域 checkIn/evaluate 為部分效果；D2 savedGame、D3 members |
| E2-S-b | B 在線，B 最後同步於 T0+29 秒；T0+30.000001 秒 時尚無前序處理 | B 原分頁同步 | 200、B 依原身分確認在線，更新 B 時間；逾時 B 勝，A 時間不變 | F3 重整或週期同步、B3 HTTP／Service.sync／Store.sync；領域 checkIn/evaluate 為部分效果；D2 savedGame、D3 members |
| E2-L-a | B 在線，B 最後同步於 T0+29 秒；T0+30 秒 時尚無前序處理 | B 送出新的離房操作 | 200、B 依已裁定狀態離房；逾時 B 勝保留 | F3 離房（可操作時）、B3 HTTP／Service.leave／Store.leave；領域 resign/evaluate 為部分效果；D2 savedGame、D3 members |
| E2-L-b | B 在線，B 最後同步於 T0+29 秒；T0+30.000001 秒 時尚無前序處理 | B 送出新的離房操作 | 200、B 依已裁定狀態離房；逾時 B 勝保留 | F3 離房（可操作時）、B3 HTTP／Service.leave／Store.leave；領域 resign/evaluate 為部分效果；D2 savedGame、D3 members |
| E2-C-a | B 在線，B 最後同步於 T0+29 秒；T0+30 秒 時尚無前序處理 | B 以新 UUID 發送「好」 | 200、B 多一筆「好」，逾時 B 勝已保存 | F4 發送（可操作時）、B4 HTTP POST。聊天 Service 或 Store 的具名入口待建；B4 GET、D2 savedGame/moves、D3 members |
| E2-C-b | B 在線，B 最後同步於 T0+29 秒；T0+30.000001 秒 時尚無前序處理 | B 以新 UUID 發送「好」 | 200、B 多一筆「好」，逾時 B 勝已保存 | F4 發送（可操作時）、B4 HTTP POST。聊天 Service 或 Store 的具名入口待建；B4 GET、D2 savedGame/moves、D3 members |
| E3-M-a | B 暫離，B 最後同步於 T0+10 秒；T0+30 秒 時尚無前序處理 | A 發送原本合法的下一手 | 403 `RECONNECT_EXPIRED`，拒絕新增棋步；維持暫停，暫無勝方 | B2 HTTP／Service.play、D2 Store.play；F2 觀測；領域 play/evaluate 為部分效果；D2 savedGame/moves、D3 members |
| E3-M-b | B 暫離，B 最後同步於 T0+10 秒；T0+30.000001 秒 時尚無前序處理 | A 發送原本合法的下一手 | 403 `RECONNECT_EXPIRED`，拒絕新增棋步；維持暫停，暫無勝方 | B2 HTTP／Service.play、D2 Store.play；F2 觀測；領域 play/evaluate 為部分效果；D2 savedGame/moves、D3 members |
| E3-S-a | B 暫離，B 最後同步於 T0+10 秒；T0+30 秒 時尚無前序處理 | A 原分頁同步 | 200 只讀適用狀態、`canAct=false`，原到期時間不變；維持暫停，暫無勝方 | F3 重整或週期同步、B3 HTTP／Service.sync／Store.sync；領域 checkIn/evaluate 為部分效果；D2 savedGame、D3 members |
| E3-S-b | B 暫離，B 最後同步於 T0+10 秒；T0+30.000001 秒 時尚無前序處理 | A 原分頁同步 | 200 只讀適用狀態、`canAct=false`，原到期時間不變；維持暫停，暫無勝方 | F3 重整或週期同步、B3 HTTP／Service.sync／Store.sync；領域 checkIn/evaluate 為部分效果；D2 savedGame、D3 members |
| E3-L-a | B 暫離，B 最後同步於 T0+10 秒；T0+30 秒 時尚無前序處理 | A 送出新的離房操作 | 403 `RECONNECT_EXPIRED`，拒絕離房或認輸改判；維持暫停，暫無勝方 | F3 離房（可操作時）、B3 HTTP／Service.leave／Store.leave；領域 resign/evaluate 為部分效果；D2 savedGame、D3 members |
| E3-L-b | B 暫離，B 最後同步於 T0+10 秒；T0+30.000001 秒 時尚無前序處理 | A 送出新的離房操作 | 403 `RECONNECT_EXPIRED`，拒絕離房或認輸改判；維持暫停，暫無勝方 | F3 離房（可操作時）、B3 HTTP／Service.leave／Store.leave；領域 resign/evaluate 為部分效果；D2 savedGame、D3 members |
| E3-C-a | B 暫離，B 最後同步於 T0+10 秒；T0+30 秒 時尚無前序處理 | A 以新 UUID 發送「好」 | 403 `RECONNECT_EXPIRED`，拒絕新增訊息；維持暫停，暫無勝方 | F4 發送（可操作時）、B4 HTTP POST。聊天 Service 或 Store 的具名入口待建；B4 GET、D2 savedGame/moves、D3 members |
| E3-C-b | B 暫離，B 最後同步於 T0+10 秒；T0+30.000001 秒 時尚無前序處理 | A 以新 UUID 發送「好」 | 403 `RECONNECT_EXPIRED`，拒絕新增訊息；維持暫停，暫無勝方 | F4 發送（可操作時）、B4 HTTP POST。聊天 Service 或 Store 的具名入口待建；B4 GET、D2 savedGame/moves、D3 members |
| E4-M-a | B 暫離，B 最後同步於 T0+10 秒；T0+30 秒 時尚無前序處理 | B 發送原本合法的下一手 | 409 `GAME_PAUSED`；維持暫停，原棋步保持 | B2 HTTP／Service.play、D2 Store.play；F2 觀測；領域 play/evaluate 為部分效果；D2 savedGame/moves、D3 members |
| E4-M-b | B 暫離，B 最後同步於 T0+10 秒；T0+30.000001 秒 時尚無前序處理 | B 發送原本合法的下一手 | 409 `GAME_PAUSED`；維持暫停，原棋步保持 | B2 HTTP／Service.play、D2 Store.play；F2 觀測；領域 play/evaluate 為部分效果；D2 savedGame/moves、D3 members |
| E4-S-a | B 暫離，B 最後同步於 T0+10 秒；T0+30 秒 時尚無前序處理 | B 原分頁同步 | 200、B 依原身分確認在線，更新 B 時間；逾時 B 勝，A 時間不變 | F3 重整或週期同步、B3 HTTP／Service.sync／Store.sync；領域 checkIn/evaluate 為部分效果；D2 savedGame、D3 members |
| E4-S-b | B 暫離，B 最後同步於 T0+10 秒；T0+30.000001 秒 時尚無前序處理 | B 原分頁同步 | 200、B 依原身分確認在線，更新 B 時間；逾時 B 勝，A 時間不變 | F3 重整或週期同步、B3 HTTP／Service.sync／Store.sync；領域 checkIn/evaluate 為部分效果；D2 savedGame、D3 members |
| E4-L-a | B 暫離，B 最後同步於 T0+10 秒；T0+30 秒 時尚無前序處理 | B 送出新的離房操作 | 200、B 在等待時仍具離開資格，保存 `resignation`、A 勝並鎖盤 | F3 離房（可操作時）、B3 HTTP／Service.leave／Store.leave；領域 resign/evaluate 為部分效果；D2 savedGame、D3 members |
| E4-L-b | B 暫離，B 最後同步於 T0+10 秒；T0+30.000001 秒 時尚無前序處理 | B 送出新的離房操作 | 200、B 在等待時仍具離開資格，保存 `resignation`、A 勝並鎖盤 | F3 離房（可操作時）、B3 HTTP／Service.leave／Store.leave；領域 resign/evaluate 為部分效果；D2 savedGame、D3 members |
| E4-C-a | B 暫離，B 最後同步於 T0+10 秒；T0+30 秒 時尚無前序處理 | B 以新 UUID 發送「好」 | 200、B 多一筆「好」，仍等待重連，暫無勝方 | F4 發送（可操作時）、B4 HTTP POST。聊天 Service 或 Store 的具名入口待建；B4 GET、D2 savedGame/moves、D3 members |
| E4-C-b | B 暫離，B 最後同步於 T0+10 秒；T0+30.000001 秒 時尚無前序處理 | B 以新 UUID 發送「好」 | 200、B 多一筆「好」，仍等待重連，暫無勝方 | F4 發送（可操作時）、B4 HTTP POST。聊天 Service 或 Store 的具名入口待建；B4 GET、D2 savedGame/moves、D3 members |
| E5-M-a | B 同時到期，兩席最後同步皆為 T0；T0+30 秒 時尚無前序處理 | A 發送原本合法的下一手 | 403 `RECONNECT_EXPIRED`，拒絕新增棋步；雙方到期作廢 | B2 HTTP／Service.play、D2 Store.play；F2 觀測；領域 play/evaluate 為部分效果；D2 savedGame/moves、D3 members |
| E5-M-b | B 同時到期，兩席最後同步皆為 T0；T0+30.000001 秒 時尚無前序處理 | A 發送原本合法的下一手 | 403 `RECONNECT_EXPIRED`，拒絕新增棋步；雙方到期作廢 | B2 HTTP／Service.play、D2 Store.play；F2 觀測；領域 play/evaluate 為部分效果；D2 savedGame/moves、D3 members |
| E5-S-a | B 同時到期，兩席最後同步皆為 T0；T0+30 秒 時尚無前序處理 | A 原分頁同步 | 200 只讀適用狀態、`canAct=false`，原到期時間不變；雙方到期作廢 | F3 重整或週期同步、B3 HTTP／Service.sync／Store.sync；領域 checkIn/evaluate 為部分效果；D2 savedGame、D3 members |
| E5-S-b | B 同時到期，兩席最後同步皆為 T0；T0+30.000001 秒 時尚無前序處理 | A 原分頁同步 | 200 只讀適用狀態、`canAct=false`，原到期時間不變；雙方到期作廢 | F3 重整或週期同步、B3 HTTP／Service.sync／Store.sync；領域 checkIn/evaluate 為部分效果；D2 savedGame、D3 members |
| E5-L-a | B 同時到期，兩席最後同步皆為 T0；T0+30 秒 時尚無前序處理 | A 送出新的離房操作 | 403 `RECONNECT_EXPIRED`，拒絕離房或認輸改判；雙方到期作廢 | F3 離房（可操作時）、B3 HTTP／Service.leave／Store.leave；領域 resign/evaluate 為部分效果；D2 savedGame、D3 members |
| E5-L-b | B 同時到期，兩席最後同步皆為 T0；T0+30.000001 秒 時尚無前序處理 | A 送出新的離房操作 | 403 `RECONNECT_EXPIRED`，拒絕離房或認輸改判；雙方到期作廢 | F3 離房（可操作時）、B3 HTTP／Service.leave／Store.leave；領域 resign/evaluate 為部分效果；D2 savedGame、D3 members |
| E5-C-a | B 同時到期，兩席最後同步皆為 T0；T0+30 秒 時尚無前序處理 | A 以新 UUID 發送「好」 | 403 `RECONNECT_EXPIRED`，拒絕新增訊息；雙方到期作廢 | F4 發送（可操作時）、B4 HTTP POST。聊天 Service 或 Store 的具名入口待建；B4 GET、D2 savedGame/moves、D3 members |
| E5-C-b | B 同時到期，兩席最後同步皆為 T0；T0+30.000001 秒 時尚無前序處理 | A 以新 UUID 發送「好」 | 403 `RECONNECT_EXPIRED`，拒絕新增訊息；雙方到期作廢 | F4 發送（可操作時）、B4 HTTP POST。聊天 Service 或 Store 的具名入口待建；B4 GET、D2 savedGame/moves、D3 members |
| E6-M-a | A、B 同時到期，兩席最後同步皆為 T0；T0+30 秒 時尚無前序處理 | B 發送原本合法的下一手 | 403 `RECONNECT_EXPIRED`，拒絕新增棋步；雙方到期作廢 | B2 HTTP／Service.play、D2 Store.play；F2 觀測；領域 play/evaluate 為部分效果；D2 savedGame/moves、D3 members |
| E6-M-b | A、B 同時到期，兩席最後同步皆為 T0；T0+30.000001 秒 時尚無前序處理 | B 發送原本合法的下一手 | 403 `RECONNECT_EXPIRED`，拒絕新增棋步；雙方到期作廢 | B2 HTTP／Service.play、D2 Store.play；F2 觀測；領域 play/evaluate 為部分效果；D2 savedGame/moves、D3 members |
| E6-S-a | A、B 同時到期，兩席最後同步皆為 T0；T0+30 秒 時尚無前序處理 | B 原分頁同步 | 200 只讀適用狀態、`canAct=false`，原到期時間不變；雙方到期作廢 | F3 重整或週期同步、B3 HTTP／Service.sync／Store.sync；領域 checkIn/evaluate 為部分效果；D2 savedGame、D3 members |
| E6-S-b | A、B 同時到期，兩席最後同步皆為 T0；T0+30.000001 秒 時尚無前序處理 | B 原分頁同步 | 200 只讀適用狀態、`canAct=false`，原到期時間不變；雙方到期作廢 | F3 重整或週期同步、B3 HTTP／Service.sync／Store.sync；領域 checkIn/evaluate 為部分效果；D2 savedGame、D3 members |
| E6-L-a | A、B 同時到期，兩席最後同步皆為 T0；T0+30 秒 時尚無前序處理 | B 送出新的離房操作 | 403 `RECONNECT_EXPIRED`，拒絕離房或認輸改判；雙方到期作廢 | F3 離房（可操作時）、B3 HTTP／Service.leave／Store.leave；領域 resign/evaluate 為部分效果；D2 savedGame、D3 members |
| E6-L-b | A、B 同時到期，兩席最後同步皆為 T0；T0+30.000001 秒 時尚無前序處理 | B 送出新的離房操作 | 403 `RECONNECT_EXPIRED`，拒絕離房或認輸改判；雙方到期作廢 | F3 離房（可操作時）、B3 HTTP／Service.leave／Store.leave；領域 resign/evaluate 為部分效果；D2 savedGame、D3 members |
| E6-C-a | A、B 同時到期，兩席最後同步皆為 T0；T0+30 秒 時尚無前序處理 | B 以新 UUID 發送「好」 | 403 `RECONNECT_EXPIRED`，拒絕新增訊息；雙方到期作廢 | F4 發送（可操作時）、B4 HTTP POST。聊天 Service 或 Store 的具名入口待建；B4 GET、D2 savedGame/moves、D3 members |
| E6-C-b | A、B 同時到期，兩席最後同步皆為 T0；T0+30.000001 秒 時尚無前序處理 | B 以新 UUID 發送「好」 | 403 `RECONNECT_EXPIRED`，拒絕新增訊息；雙方到期作廢 | F4 發送（可操作時）、B4 HTTP POST。聊天 Service 或 Store 的具名入口待建；B4 GET、D2 savedGame/moves、D3 members |

### 定時處理與第二期限

| 候選 | 依據 | 前提與操作 | 可觀察結果 | 候選邊界 |
| --- | --- | --- | --- | --- |
| T01 截止前 A 送訊 | FR-010、012，sendMessage | B 在線；A 在 T0+29.999999 秒原身分發送「好」 | 成功、訊息增一筆，原時間保留，仍暫停 | F4；B4 send/list；D3 members；B3 sync/定時會干擾 |
| T02 截止前 A 落子 | FR-005、009、010 | B 在線；A 是正確輪次，於 T0+29.999999 秒直接落子 | 409 `GAME_PAUSED`；原時間與棋步保持，無到期勝負 | B2 HTTP/Service.play、D2 Store.play；D3 members、D2 savedGame/moves；領域 evaluate |
| T03 定時逾時裁定 | FR-010；plan B3 | A 在 30 秒到期，B 在線；只有定時評估 | 首讀已保存 `timeout`、B 勝，時間及棋盤保留 | B3 定時、D3 Store.assessRooms；D2 savedGame/moves、D3 members；領域 evaluate |
| T04 定時維持等待 | FR-010；plan B3 | A 在 30 秒到期，B 可重連但 away；只有定時評估 | 等待而無終局，雙方時間保留；暫停保存的歸因須獨立證明 | B3 定時、D3 Store.assessRooms；D2 savedGame、D3 members；領域 evaluate；F3 或 B3 sync 可能補寫 |
| T05 定時作廢 | FR-010；plan B3 | A、B 同時到期，只有定時評估 | 首讀已保存 `void`、勝方空且棋步不變 | B3 定時、D3 Store.assessRooms；D2 savedGame/moves、D3 members；領域 evaluate |
| T06 B 後到期 | FR-010、US2-4 | A 在 T0+30 秒到期，B 最後在線 T0+10 秒；比較固定各房首次評估在 T0+39.999999 秒、+40 秒、+40.000001 秒 | 門檻前等待；正好 40 秒或稍後為已保存 `void`，沒有勝方 | B3 定時或任一原席 sync；D3 Store.assessRooms/sync；D2 savedGame/moves、D3 members；領域 evaluate |
| T07 B 在自己門檻前回 | FR-010、US2-4 | A 已到期，B 最後在線 T0+10 秒；B 於 T0+39.999999 秒同步 | B 確認在線並獲逾時勝；A 時間及棋步保持 | F3；B3 HTTP/Service/Store.sync；D2 savedGame、D3 members；領域 checkIn |
| T08 B 達門檻時回 | FR-010、US2-4 | 同前提，B 在 T0+40 秒同步 | B 已到期，200 只讀 `void`、`canAct=false`，不更新 B 時間 | F3；B3 HTTP/Service/Store.sync；D2 savedGame、D3 members；領域 checkIn |
| T09 B 剛好達 5 秒而 A 到期 | FR-009、010、US2-4 | A 在 T0+30 秒首次評估到期，B 最後確認為 T0+25 秒 | B 已 away，等待 B 返回，暫無勝方 | B3 定時或 A sync；D3 Store.assessRooms/sync；D2 savedGame、D3 members；領域 evaluate |
| T10 B 差微秒達 5 秒而 A 到期 | FR-009、010、US2-4 | A 在 T0+30 秒首次評估到期，B 最後確認為 T0+25.000001 秒 | B 在線，保存 `timeout`、B 勝 | B3 定時或 A sync；D3 Store.assessRooms/sync；D2 savedGame、D3 members；領域 evaluate |
| T11 已有裁定，雙方再到期 | FR-010、015、016 | A 到期且 B 獲勝已提交，稍後 B 也過期，A/B 分別返回 | 原 `timeout`、B 勝及棋步保留，原到期時間不重設 | F3；B3 HTTP/Service/Store.sync；D2 savedGame、D3 members；B3 定時亦可能先評估 |
| T12 排程與 B 同步重疊 | FR-010、016；plan B3 | A 已到期、B away 但有期限；比較排程先提交與 B 同步先提交 | 排程先提交可觀察等待，B 成功返回後保存 B 勝；同步先提交即 B 勝。終局始終只有一次 | B3 HTTP/Service/Store.sync、B3 定時/D3 assessRooms；D2 savedGame、D3 members；領域 checkIn/evaluate |
| T13 截止前發訊、截止後裁定 | FR-010、012、015 | A 的 29.999999 秒合法訊息先提交；到 30 秒 B 在線 | 原訊息保留，期限不延長，逾時 B 勝 | B4 send/list、B3 定時/sync；D2 savedGame、D3 members |
| T14 到期後唯讀現有訊息 | FR-010、012、013；listMessages、D1/D3 | A 到期且未主動離開，先保存逾時終局，A 仍有原會籍 | GET 依會籍取原訊息，時間保持；送訊仍遭拒 | B4 list/send；D3 members；B3 sync 可驗 canAct，會評估時間 |

## US3 訊息

| 候選 | 依據 | 前提與操作 | 可觀察結果 | 候選邊界 |
| --- | --- | --- | --- | --- |
| C01 雙頁訊息完整旅程 | FR-012、013、015、SC-005、US3-1/2 | 另建房，雙方各送「先下了」「好」；C 用自己的身分讀；A 原頁重整 | A/B 相同順序、暱稱與文字，C 看見 0 則，重整後原訊息仍在 | F4/F3；B4 send/list；B3 sync 可帶訊息；D4 GET |
| C02 對局聊天不動棋 | FR-012、US3-1 | 一手盤、輪 B；A 送「好」 | 增加一筆 A 訊息，盤、手及輪次不變，A 仍不是當前玩家 | F4/F2；B4 send/list；D2 savedGame/moves；D3 members |
| C03 等候聊天 | FR-012、規格 Assumptions | 兩人入房未準備；A 送「好」 | B 讀到一筆 A 訊息，準備狀態保持、無棋局 | F4；B4 send/list；D1 members；D2 savedGame |
| C04 終局聊天 | FR-012、015、規格 Assumptions | 直連四終局，兩席仍有權；B 送「好」 | 提交一則 B 訊息；已保存盤、勝方、終局不變 | F4；B4 send/list；D2 savedGame |
| C05 外人讀 | FR-013、SC-005、US3-2 | 房內已有兩則，C 有房碼及自己的 Bearer，知道房間 ID，只請求讀取 | 403 `ROOM_FORBIDDEN`，回應不含訊息 | F4；B4 list；B3 sync 為另一可取訊息且會評估的路徑 |
| C06 外人寫 | FR-013、016、US3-2、跨故事 2 | 同前提，C 送合法「好」 | 403 `ROOM_FORBIDDEN`，授權讀取的原清單不新增 | F4；B4 send/list |
| C07 缺憑證 | FR-013、016；OpenAPI SeatBearer | 對已有訊息房，分別匿名 GET 及 POST「好」 | 401 `UNAUTHORIZED`；無洩露及新增 | B4 list/send；原成員 GET 首讀 |
| C08 空白 | FR-013、US3-2 | A 送兩個空格 | 400 `MESSAGE_BLANK`、畫面「請輸入訊息」；原清單順序保持 | F4；B4 send/list |
| C09 空字串 | FR-013、US3-2；SendMessage | A 送空字串 | 拒絕，原清單保持。合約有格式驗證與空白規則，採共通可觀察效果 | F4；B4 send/list |
| C10 一碼位 | FR-012、013；SendMessage | A 送「好」 | 接受單一非空白碼位，雙頁可讀 | F4；B4 send/list |
| C11 99 碼位 | FR-012、013；SendMessage | A 送 99 個「好」 | 成功，逐字保留，清單新增一項 | F4；B4 send/list |
| C12 正好 100 碼位 | FR-012、013；SendMessage | A 送 100 個「好」 | 成功，逐字保留，清單新增一項 | F4；B4 send/list |
| C13 代理對的碼位計數 | FR-012、013；規格 Assumptions | A 送 100 個 U+1F600 | 以 100 個碼位通過，讀回原訊息 | F4；B4 send/list |
| C14 超過 100 碼位 | FR-013、US3-2 | A 送 101 個「好」 | 拒絕超長，畫面「訊息最多 100 字」，既有清單順序保持 | F4；B4 send/list |
| C15 含標記 | FR-014、US3-3；UI §5 | A 送 `<b>將軍</b>` | B 看見原字串，沒有由該訊息建立的粗體標記元素 | F4；B4 send/list 保留原文字 |
| C16 保留合法周圍空格 | FR-012、013、014；sendMessage | A 送 ` 好 `（前後各空一格） | 讀回及呈現所送原文字，訊息不被裁剪 | F4；B4 send/list |
| C17 送訊原操作重送 | FR-012、015、016、跨故事 2 | A「好」的成功回應遺失，B 又送另一句，A 同 UUID 重送 | A 原收據與原序號，清單仍只有兩則新增訊息，順序保持 | B4 send/list；F4 |
| C18 同一訊息請求重疊 | FR-016、跨故事 2 | A 同 UUID 同內容並送兩次 | 只有一則已確認的訊息，同一收據 | B4 send/list；F4 |
| C19 各送一則並行 | FR-012、015、016 | A 與 B 用不同 UUID 同時送不同文字 | 各提交一則，序號不同，兩席以同一序列讀到兩則；合法提交順序決定位置 | B4 send/list；F4；B3 sync 也可讀回 |
| C20 同文不同操作 | FR-012、016；sendMessage | A 對「好」用兩個新 UUID 先後提交 | 兩則不同序號，同文不誤判成重送 | B4 send/list |
| C21 離開前送訊 | FR-012、013、016 | A 訊息先提交，A 再離開，B 唯讀清單 | A 的已確認訊息保留，A 已失去會籍操作權 | F4/F3；B4 send/list；B3 leave；D1 members |
| C22 離開後送訊 | FR-012、013、016 | 倒轉上列順序，A 釋位後用原憑證送新的「好」 | 拒絕，B 讀到的原序列不增 | B3 leave；B4 send/list；D1 members |
| C23 跨房讀 | FR-012、013、015 | A 在另外房間有會籍，以該憑證讀無其身分的此房 | 拒絕讀取且無此房訊息；原兩房清單未互相混入 | B4 list；B3 sync 為另一暴露來源 |
| C24 已釋位舊會員讀 | FR-013；listMessages | A 曾是發訊者，已在等候房釋位；B 留在房內 | A GET 被拒，B GET 仍看到已提交文字 | B3 leave；B4 list；D1 members |

## 跨操作競爭、權限與保存候選

| 候選 | 依據 | 前提與操作 | 可觀察結果 | 候選邊界 |
| --- | --- | --- | --- | --- |
| X01 同鍵不同動作 | FR-016；OpenAPI 概要、D1 | A 同 UUID 先成功準備，仍在等候，再用同 UUID 離開 | 409 `OPERATION_CONFLICT`，原準備及座位保留 | B1 ready/B3 leave；D1 ready/leave/members |
| X02 同鍵不同目標 | FR-016；OpenAPI 概要、D1 | A 有兩房會籍；先在一房送訊，再用同 UUID 同文送另房 | 409 `OPERATION_CONFLICT`，第二房無新增 | B4 send/list；D1 收據唯一性 |
| X03 同鍵不同輸入 | FR-016；OpenAPI 概要、D1 | A 在一房用同 UUID 先送「好」，再改成「再一局」 | 409 `OPERATION_CONFLICT`，保留「好」 | B4 send/list；D1 收據唯一性 |
| X04 不同憑證同鍵 | FR-016；OpenAPI 概要、D1 | A、B 對同房各以同字串 UUID 準備 | 兩席各自準備且只啟動一局 | B1 ready；D1 ready/members；D2 savedGame |
| X05 跨房同鍵重疊 | FR-016；資料模型 D1 收據 | 同一 A 在兩個等候房都可送訊，對兩房同鍵重疊送出 | 恰一方有新增；失去競爭者回滾並覆讀勝方收據，識別衝突 | B4 send/list；D1 收據約束，具名聊天 Store 待建 |
| X06 外人準備 | FR-016、跨故事 2 | 等候雙席，C 送準備 | 403 `ROOM_FORBIDDEN`，兩席準備與棋局不變 | B1 ready；D1 ready/members；D2 savedGame |
| X07 外人落子 | FR-016、跨故事 2 | 一手盤，C 送合法棋局、手數及欄 | 403 `ROOM_FORBIDDEN`；盤與手數保持 | B2 play；D2 play/moves/savedGame |
| X08 外人離開 | FR-016、跨故事 2 | 對局中 C 對 A/B 房送離開 | 403 `ROOM_FORBIDDEN`；兩席與結果保持 | B3 leave；D1 members；D2 savedGame |
| X09 外人同步 | FR-011、016、跨故事 2 | 原房有已確認棋步/訊息，C 送同步 | 403 `ROOM_FORBIDDEN`，無該房快照或訊息 | B3 sync 各層；D3 members |
| X10 建房中斷 | FR-015、016；D1 交易 | 已準備建立房及席，提交前資料存取失敗，之後重試同操作 | 無只建房沒建席的可見狀態，重試只得到一間房一席 | B1 create；D1 registerRoom/members；故障切點控制待證 |
| X11 開局中斷 | FR-003、015、016；D1–D2 | 合法第二席準備，交易內建立棋局或保存收據前中斷，重試 | 原提交未半開局，重試後只有一局、一次收據 | B1 ready；D1 ready/members；D2 savedGame；故障切點控制待證 |
| X12 落子中斷 | FR-005、015、016；D1–D2 | 合法一手寫入與收據一起提交前中斷，重試原操作 | 首讀無半提交棋步，重試後手數只加一 | B2 play；D2 play/moves/savedGame；故障切點控制待證 |
| X13 認輸中斷 | FR-008、015、016；D1–D2 | 有權 A 開始離開；裁定與席位釋放或收據提交前失敗 | 原會員及棋局保持；重試同操作一併釋位與確認唯一認輸結果 | B3 leave；D1/D3 members；D2 savedGame；故障切點控制待證 |
| X14 送訊中斷 | FR-012、015、016；D1/D4 | 合法送出但訊息、順序與收據提交前中斷，之後重試 | 首讀原清單，重試後只出現一則已確認訊息 | B4 send/list；D4 GET；故障切點控制待證 |
| X15 定時處理中斷 | FR-010、015、016；plan B3、D2–D3 | 已達截止，本房定時交易遇資料存取錯誤；下次單獨觸發定時評估 | 本次回滾、時間及原棋步保持，下次依原時點得應有唯一裁定 | B3 定時/D3 assessRooms；D3 members、D2 savedGame/moves；B3 sync 可改寫，故障控制待證 |
| X16 已確認後失聯／重啟重送 | FR-015、016、跨故事 1/2；D1 收據 | 成功首手或訊息的回應已遺失，服務重啟且期限內以相同憑證重送原請求 | 復原原收據、原手數/訊息序號，沒有重覆生效 | B2 play 或 B4 send；D2 savedGame/moves、D4 GET、B3 sync 會改狀態 |
| X17 拒絕操作回放 | FR-016；OpenAPI 概要、D1 | B 等候 A 回合時嘗試一手且受拒，棋局再變化；以同憑證重送完全相同輸入 | 原 HTTP 狀態與拒絕結果，沒有棋步；若重送跨期限，另依期限保存規則 | B2 play；D2 moves/savedGame；B3 定時／sync 可改寫結果 |
| X18 離開與最後空位 | FR-002、007、016 | 一席等候房，A 離開已提交才由 C 加入原碼 | 關閉房拒絕加入，無新席與新局 | B3 leave、B1 join；D1 leave/joinRoom/members |
| X19 最後空位與離開 | FR-002、007、016 | 同前提，C 入房先提交；A 再離開 | C 留在未閉房、準備清空，後續 D 可補位 | B1 join、B3 leave；D1 joinRoom/leave/members |
| X20 兩次主動離開爭裁定 | FR-008、016 | 雙方仍有資格，兩個不同原身分離開重疊，分別控制 A 或 B 先提交 | 首個認輸決定勝方，後一次釋位不改判，保存同一終局 | B3 leave 各層；D2 savedGame；D1 members；F3 |
| X21 請求同時跨過失效時刻 | FR-010、016；OpenAPI 概要 | 合法非同步命令在截止前送出，在截止時才評估。另以已在截止前提交的版本比較 | 已提交過的操作保持。尚未確認的操作依評估時的原時間判資格；應保存的裁定於回應前提交 | B2 play、B3 leave、B4 send；D2 savedGame、D3 members、D4 GET；控制處理時點待證 |
| X22 最後確認後 30 秒內重送既有成功 | FR-010、016；OpenAPI 概要 | 先成功送棋或送訊，原回應遺失；其後有另一方逾期；原操作者未逾期，以同 UUID 回放 | 原操作收據與原 HTTP 狀態，沒有第二個棋步或訊息，保存到期應有的結果，回應中可見房以當前快照為準 | B2 play 或 B4 send；D2 savedGame/moves、D4 GET、D3 members；B3 定時/sync 是可能的寫入者 |

## 階段界線

上述保留原始情境列及各公開候選。涉及 30 秒而有歸因要求的列，首讀應在目標回應或定時交易提交後、任何下一次同步或可寫命令之前。Store 唯讀方法可觀察保存的棋局、手數及仍有效持有席位的時間。房間暫停狀態與修復來源可能仍欠獨立證據。隔離或寫入順序須由後續可執行接線驗證，並保留實際 HTTP、授權與畫面的整合路徑。
