# 四子棋線上雙人對戰｜情境候選（合併前）

來源相對於專案根。下文 S 為 `specs/001-connect-four-online/spec.md`、C 為同目錄 `contracts/openapi.yaml`、D 為 `data/data-model.dbml`、U 為 `ui/plan.md`、R 為 `research.md`，P 為 `plan.md`。技術層級取自 `techstack.md`。沒有通知規劃，P 指定同步無獨立通知端點。

## 選案前語意檢查

- 期限及處理責任（S FR-009、FR-010、FR-016；C info.description 及 B2、B3、B4）。固定已開局、原席位、有效請求、恰達 30 秒，到回應前首次讀取。同一局可以由目標請求或排程完成相同裁定，但延至後續讀取才保存違反 C；因此保存時點確定，執行來源需要隔離。落子被拒須保留棋盤和手數，獨立裁定可改結果。同步可令未過期離線者返回，落子、離開與傳訊均不更新最後在線。離開先受既定／應有終局限制，尚無終局而仍具資格的原席位可在暫停期認輸。聊天在等候、對局和終局仍可使用，逾期者不具送訊資格。
- 授權與收據（S FR-002、FR-011、FR-013、FR-016；C info.description、各端點；D D1）。已執行相同命令的重送有原收據與原 HTTP 狀態，當前快照可不同。當前授權不能由公開房碼取得。已離開的重送只有收據。競爭可由先完成者任一勝出，但不得雙成功。
- 結果與版序（S FR-003～FR-006；C GameSnapshot、RoomSnapshot；U §3.4、§5）。抽籤可令兩席任一為先手，固定抽籤兩組。棋盤由頂到低序列化，落點列從底算。連四優先於滿盤和局。暫停時保留原回合可見值依 C 容許；不對暫停中的可空欄位固定單一值。終局後操作不改結果。舊 revision 不能覆寫，等 revision 不強制增加。
- 首次觀測能力（R §3、§4；C B4 GET）。Store members/moves/savedGame 是唯讀。日常同步 POST 會續期和評估，無法作首次唯讀裁定證據。聊天 GET 可讀訊息但不能讀終局。HTTP 的 online 排程競合是控制能力問題。沒有阻礙必要需求解讀的待決決策。

## 非時間候選

每列列出前提、輸入、首次觀測及預期。案例合併前保留各界線與角色。

| 候選 | 前提與操作 | 首次觀測及預期 | 來源／公開候選 |
| --- | --- | --- | --- |
| Q01 | 空資料，以小明憑證建房 | 回應有唯一房碼、小明一席 | S FR-001；C create、Service.create、Store.registerRoom/createRoom、F1 |
| Q02 | 同小明憑證及建房操作 ID 重送 | 原房間、會員及收據 | S FR-016；C create、Service.create、Store.registerRoom；createRoom 沒有操作 ID |
| Q03 | 用房碼填唯一空席 | 兩席同房，席位不同 | S FR-001；C join、Service.join、Store.joinRoom/addMember、F1 |
| Q04 | 原加入者同 ID 重送 | 原收據原會員 | S FR-016；C join、Service.join、Store.joinRoom |
| Q05 | 唯一空席同時兩人搶位 | 一個 201、一個 ROOM_FULL；members 兩席 | S FR-002、FR-016；C join、Service.join、Store.joinRoom |
| Q06 | 兩席滿，第三人加 | 409 ROOM_FULL | S FR-002；C join、F1 |
| Q07 | 從未分配的房碼 | 404 ROOM_NOT_FOUND | S FR-002；C join、F1 |
| Q08 | 空房關閉，舊碼重入 | 404 ROOM_NOT_FOUND | S FR-002、FR-007；C join、leave；Store.leave/joinRoom、F1 |
| Q09 | 兩席中一人準備 | 本席 ready、另一席未準備、game null | S FR-003；C ready、Service.ready、Store.ready、F1 |
| Q10 | 第二席準備，先手選小明 | 兩席同局、空盤、首手小明 | S FR-003；C ready、Store.ready、F1/F2 |
| Q11 | 第二席準備，先手選小華 | 兩席同局、空盤、首手小華 | 同 Q10，抽籤結果不同 |
| Q12 | 並發兩席準備、同 ID 重送、再以新 ID 準備 | 僅一局、原先手、原收據 | S FR-003、FR-016；C ready、Store.ready/savedGame |
| Q13 | 等候房一人已準備，另一人離開 | 剩餘席取消準備，新人可補位 | S FR-007；C leave、join、Store.leave/members/joinRoom、F1 |
| Q14 | 等候房最後一人離開 | 關房，舊碼失效 | S FR-007；C leave、join、Store.leave/members、F1 |
| Q15 | 合法落第一手、同欄下一手 | 落底及疊高；手數、輪替及列正確 | S FR-004、FR-005；C moves、Service.play、Store.play/addMove、OnlineRoom.play、F2 |
| Q16 | 非當前玩家落下一手 | WRONG_TURN，首次 moves/savedGame 保留棋盤手數結果 | S FR-005；同 Q15 |
| Q17 | 當前玩家用舊手數或舊棋局 | STALE_TURN，已存棋步不變 | S FR-005；同 Q15 |
| Q18 | 當前玩家落第 0 欄或第 8 欄 | INVALID_COLUMN，已存棋步不變 | S FR-005；同 Q15 |
| Q19 | 欄已滿 6 顆仍落該欄 | COLUMN_FULL，已存棋步不變 | S FR-005；同 Q15 |
| Q20 | 已終局現有玩家再落子 | GAME_FINISHED，唯一原終局 | S FR-005、FR-016；同 Q15 |
| Q21 | 直向、橫向、兩個斜向各落最後一手 | connect_four、勝方及完成盤 | S FR-006；同 Q15 |
| Q22 | 42 手且沒有連四 | draw，勝方空 | S FR-006；同 Q15 |
| Q23 | 第 42 手才連四 | connect_four 優先於 draw | S FR-006、Assumptions；同 Q15 |
| Q24 | 同憑證、同 ID 同時落子且遺失回應重送；新 ID 舊手數另測 | 原收據、只增加一手；新 ID 拒絕 | S FR-016、SC-003；C moves、Store.play/moves |
| Q25 | 新畫面 v9 再收同房 v8，或收到其他房 | 畫面當前玩家、手數和盤面仍 v9 | S FR-004；C revision、U §3.4、§5，F2 |
| Q26 | 同機雙人一手、人機玩家後一手 | 可進兩模式，紅黃輪替，電腦走棋期間停止輸入 | S FR-017；U O5、§4，F1 |
| Q27 | 線上有紅黃棋 | 深藍背景、紅黃棋、指定系統字型 | S FR-018；U §2，F1/F2 |
| Q28 | 兩前景頁、無附加延遲，合法確認一次 | 對方該手和新回合在 2 秒內 | S NFR-001、SC-002；R §2，F2/B3 |
| Q29 | 對局自願離開，另一席在線 | 對手勝、鎖盤；重送原離開 | S FR-008、FR-016；C leave、Service.leave、Store.leave、OnlineRoom.resign、F3 |
| Q30 | 同房兩名玩家送兩則、返回、重新開 HTTP | 兩份清單同順序、作者、內容，原盤及回合相同 | S FR-012、FR-015、SC-004；C messages POST/GET、sync；F4/F3 |
| Q31 | 第三分頁只持房碼嘗試讀、寫、接原位 | 無訊息外洩；不可改席 | S FR-011、FR-013、SC-005；C GET/POST messages、sync/join，F3/F4 |
| Q32 | 字串空白、99/100/101 Unicode 碼位，含補充平面 | 空白及 101 拒絕；99/100 保存原值 | S FR-013；C SendMessage、D D4，F4 |
| Q33 | 送 `<b>將軍</b>` | DOM 顯示字面、訊息無 b 元素 | S FR-014；C messageText、U §5，F4 |
| Q34 | 同一 chat 操作 ID 並發及重播；同 ID 改內容 | 一個順序號；改內容被 OPERATION_CONFLICT 拒絕 | S FR-016；C messages POST/GET |
| Q35 | 終局留在原房時聊天、同房已確認結果經服務重啟 | 有資格原席可聊天，結果勝方與訊息順序保持 | S FR-012、FR-015；C messages、sync；D D2/D4 |

## 時間、授權與裁定候選

`t0=2026-12-13T00:00:00Z`。甲是小明，乙是小華；建立同房時皆 t0。手數以前置合法欄序列固定，讓當前玩家就是要驗證的操作人，避免預先受到 WRONG_TURN。表中 26、20 分別代表最後在線更新到 t0+26 秒、t0+20 秒，故 t30 時仍在線或暫離未到期。「無首讀副作用」指獨立 `members/moves/savedGame`，聊天資料另用 `GET .../messages`。

| 候選 | 時點與角色，目標操作 | 預期首次觀測 | 來源／可能改寫者 |
| --- | --- | --- | --- |
| T01 | 甲 4.999 秒未同步、乙當前合法落子 | 手數增加，未達暫離 | S FR-005、FR-009；C moves；sync/assessRooms 可改狀態 |
| T02 | 甲恰 5 秒、乙在線且當前落子 | GAME_PAUSED，原棋步；線上頁顯示等待 | S FR-009；C moves/sync；F3、Store.play/assessRooms |
| T03 | 甲 5.001 秒、乙當前落子 | 同 T02；測範圍內點 | 同 T02 |
| T04 | 甲在 t29.999 原憑證 sync，乙 t26 在線 | 甲續期，雙席恢復，舊盤原回合 | S FR-010、FR-011；C sync、Store.sync、Service.sync、OnlineRoom.checkIn、F3 |
| T05 | 甲 t30 同步，乙 t26 在線 | timeout 給乙，甲不續期，已存相同 | 同 T04；assessRooms 可先寫 timeout |
| T06 | 甲 t30.001 同步，乙 t26 在線 | 同 T05；超界內點 | 同 T05 |
| T07 | 甲 t30 同步，乙 t20 暫離 | paused/in_progress，甲不續期 | 同 T05；乙同步可改終局 |
| T08 | 從 T07 前提由乙在 t30 同步 | 乙續期並獲 timeout，甲不續期 | C sync；排程無法在乙仍 away 時直接造成乙在線 |
| T09 | 甲乙同 t0，t30 甲同步 | void 無勝方，兩席不續期 | S FR-010；C sync；assessRooms 同樣可寫 void |
| T10 | 甲 t0、乙 t20；無人同步至 t50，評估 | void 無勝方，兩席原 timestamps | S FR-010、P B3；Store.assessRooms、排程；sync 可補救 |
| T11 | 甲 t0、乙 t26，t30 甲是當前棋手送合法 moves | RECONNECT_EXPIRED；未加棋，乙 timeout 勝，甲不續期 | S FR-005、FR-010；C info/moves；Store.play、Service.play、F2，sync/assessRooms 可補寫 |
| T12 | 甲 t0、乙 t26，t30 乙是當前棋手送合法 moves | GAME_FINISHED；未加棋，乙 timeout 勝，時間不續期 | 同 T11，保留有效角色的不同拒絕原因 |
| T13 | 甲 t0、乙 t20，t30 甲當前送合法 moves | RECONNECT_EXPIRED；paused，在進行中、沒有落子或續期 | 同 T11，受影響對手仍暫離 |
| T14 | 甲 t0、乙 t20，t30 乙當前送合法 moves | GAME_PAUSED；沒有落子或續期，不可因操作返回 | 同 T11，仍有資格但暫離 |
| T15 | 甲乙 t0，t30 甲當前送合法 moves | RECONNECT_EXPIRED；void、沒有落子或續期 | 同 T11，雙到期終局 |
| T16 | 甲 t0、乙 t26，t30 甲 leave | RECONNECT_EXPIRED；仍有原席供查，乙 timeout，沒有認輸或續期 | C info/leave；Store.leave、Service.leave、F3；sync/assessRooms 可補寫 |
| T17 | 甲 t0、乙 t26，t30 乙 leave | 離開本身可執行；乙 timeout 勝不可改成甲獲 resignation | C info/leave；同 T16 |
| T18 | 甲 t0、乙 t20，t30 甲 leave | RECONNECT_EXPIRED；暫停，無認輸或續期 | 同 T16 |
| T19 | 甲 t0、乙 t20，t30 乙 leave | 具資格玩家自願離開，甲獲 resignation；乙離開不報到 | S FR-008/010；C leave；同 T16 |
| T20 | 甲乙 t0，t30 甲 leave | RECONNECT_EXPIRED；void、無認輸或續期 | 同 T16 |
| T21 | 甲 t0、乙 t26，t30 甲 POST messages | RECONNECT_EXPIRED；沒有訊息，乙獲 timeout | C info/messages，HTTP、F4；sync/assessRooms 可補寫；無 Store chat 宣告 |
| T22 | 甲 t0、乙 t26，t30 乙 POST messages | 有資格可傳訊；乙 timeout 勝，乙不續期 | 同 T21 |
| T23 | 甲 t0、乙 t20，t30 甲 POST messages | RECONNECT_EXPIRED；無訊息、暫停且仍在進行中 | 同 T21 |
| T24 | 甲 t0、乙 t20，t30 乙 POST messages | 有效席仍可傳訊；暫停、乙不續期 | 同 T21 |
| T25 | 甲乙 t0，t30 甲 POST messages | RECONNECT_EXPIRED；無訊息，void | 同 T21 |
| T26 | 甲 t0、乙 t26，t30 排程評估，沒有請求 | 乙 timeout 勝；不需玩家同步 | P B3；Store.assessRooms，online scheduler |
| T27 | 甲 t0、乙 t20，t30 評估，後乙同步 | 首評估只暫停，乙同步才 timeout | P B3、S FR-010；Store.assessRooms/sync |
| T28 | 終局先保存，後同步、定時評估、落子、離開、聊天 | 原終局及原勝方仍一致 | S FR-016；C info；Store.savedGame、C 各入口 |
| T29 | 29.999 秒內原頁重整；服務分開重啟 | 原會員原棋局及棋步；不同頁無法取回 | S FR-011、FR-015；F3、C sync/join；R §3～4 |
| T30 | 主動落子、離開、訊息只作業務操作 | 最後在線不被更新；拒絕也適用，離開的活動席不可讀時核對可觀察的另一席及裁定 | S FR-010；C info、D D3；members 首讀 |
| T31 | 兩局同時，在其中一局故障或重試 | 只有該房規則可改且未提交副作用不可見 | P B3、D 交易；需有可驗證的故障入口，現有證據未提供 |
