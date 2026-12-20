# 選案前情境候選：四子棋線上雙人對戰

唯一規劃目標為 `specs/001-connect-four-online/spec.md`。下列 `spec`、`API`、`DBML`、`UI`、`research` 依序指同目錄的 `spec.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`、`research.md`。介面沿用同目錄 `plan.md`。

## 選案前語意檢查

- FR-005 的拒絕保護棋盤、手數及結果。FR-010 到期裁定是獨立業務效果。API `info.description` 明定有影響的操作即使遭拒也須在回應前完成保存，`POST …/moves` 對結果明載例外。固定小明仍在線且輪到他，小華最後在線恰滿 30 秒，尚無終局。小明送合法形狀的下一手時，禁止寫該手，但應在回應前保存小明逾時勝。拒絕時全狀態不變的讀法由明載例外排除。
- FR-010、D3、API `sync`：滿 5 秒為離線，滿 30 秒逾期。只有同步更新最後在線。逾期玩家可同步讀等待或終局，不能更新期限，其他具授權的命令仍按各自資格處理。若對手仍離線且未到期，等待對手回來或到期。有效席在暫停可認輸，終局確定後的離開不改判。API `GET …/messages` 為純讀，沒有觸發期限評估的要求。
- 固定相同角色、時間、合法請求與首次觀測後，判定所需盤面、期限、裁定及轉換有來源。多重驗證失敗的錯誤碼優先序沒有明載。候選以單一錯因和各分支可確定的拒絕、收據或持久狀態為斷言，不新增優先序。

## 角色與固定資料

小明 A／紅、小華 B／黃、小美 C 與阿文 D 是獨立憑證。房碼、房間、棋局、會員 ID 引用建立或加入回傳值。各新命令使用不同 UUID，重送保留原 UUID 及 body。時間原點 T = 2026-12-13T00:00:00Z。除另註，已有小明落在第 1 欄最底格，下一手小華、第 2 手。時間分支使用明列先手或改由小華先走以讓小明可行棋。5 秒與 30 秒的界線前後以 1 微秒分隔。不同列預設隔離資料、時鐘與請求。

## 房間／行棋候選

| 個別候選 | 前提及具體操作 | 首次觀測與預期 | 依據／候選邊界 |
| --- | --- | --- | --- |
| 建房 | A 暱稱小明，送 create | 201；一個有效紅席、waiting、回傳房碼 | FR-001；B1、registerRoom／createRoom，F1 |
| 建房重送 | A 初次已成功但回應丟失，重送 create | 原收據及同房同席；不另建 | FR-016；B1、registerRoom |
| 換內容 | A 用原 create UUID 改暱稱小強 | 409 OPERATION_CONFLICT；不得修改原席 | FR-016；B1、registerRoom |
| 換操作 | B 加入後以原 UUID 送 ready | OPERATION_CONFLICT；B 保持未準備 | FR-016；B1、joinRoom／ready |
| 換目標 | A 已在兩個房間，以房 1 的 ready UUID 對房 2 發 ready | OPERATION_CONFLICT；房 2 原狀 | FR-016；B1、ready |
| 未知碼 | C 加入未分配的 NOTFOUND | 404 ROOM_NOT_FOUND；無會員 | FR-002；B1、joinRoom、F1 |
| 已關碼 | A 最末離開，C 用舊碼加入 | 404 ROOM_NOT_FOUND；不復開 | FR-007；B1/B3、joinRoom／leave、F1 |
| 最後一席 | B 加入 A 房，尚無其他人 | 同一房，席位與 A 不同 | FR-001；B1、joinRoom／addMember、F1 |
| 滿房 | A、B 等候，C 加入 | 409 ROOM_FULL；保留兩席 | FR-002；B1、joinRoom、F1 |
| 最後席競爭 | C、D 各有新 UUID，同時競逐 A 房唯一空席 | 恰一 201，另一 ROOM_FULL；兩席 | FR-002/016；B1、joinRoom |
| 同一加入重送 | C 對唯一空席送兩次同 UUID | 原席及原收據恰一次 | FR-016；B1、joinRoom |
| 新操作重入 | A 等候，再用自己的憑證和新 UUID 加入 | 409 ALREADY_JOINED；一席 | API join；B1、joinRoom |
| 首席準備 | A、B 都未準備，A 準備 | A true、B false；無棋局 | FR-003；B1、ready，F1 |
| 第二席準備／雙方並發 | A 先準備後 B 準備，另組 A/B 並發準備 | 同一局、空盤、固定先手；並發只有一局 | FR-003/016；B1、ready；savedGame 只讀 |
| 同一準備重送 | B 的第二次準備用原 UUID | 同收據、同局、盤面未重置 | FR-003/016；B1、ready |
| 先手另一分支 | 交換可控先手值使 B 先手 | 雙方同一 B 先手、空盤 | FR-003；B1、ready；研究 §4 |
| 等候離開與補位 | A 已準備、B 離開，C 加入 | A 準備 false；C 只取空席，舊 B 不可續局 | FR-007/011；B3/B1、leave／joinRoom、F1 |
| 未授權寫棋 | C 知房識別而無席；送合法形狀 | 403 ROOM_FORBIDDEN；原步序 | FR-016；B2、Service.play／Store.play |
| 重力與輪換 | A 第 1 手、B 第 2 手皆下第 1 欄 | 落點自下第 1、2 列；回 A | FR-004/005；B2、play；OnlineRoom.play；F2 |
| 錯玩家 | B 於 A 回合提交合法欄與正確手數 | WRONG_TURN；棋局不動 | FR-005；B2、Store.play／OnlineRoom.play |
| 過時手數 | 當前席以同棋局送第 1 手但現在第 2 手 | STALE_TURN；棋局不動 | FR-005；B2、Store.play／OnlineRoom.play |
| 舊棋局 | 當前席以其他局 ID 及正確手數送出 | STALE_TURN；棋局不動 | API moves；B2、Store.play |
| 滿欄 | 同欄交替六次後當前席再下該欄 | COLUMN_FULL；棋局不動 | FR-005；B2、Store.play／OnlineRoom.play |
| 低／高欄 | 當前席分別送 0、8 | INVALID_COLUMN；棋局不動 | FR-005；B2、Service.play／Store.play |
| 已終局下棋 | 七手直勝後仍有席的 A 請求第 8 手 | GAME_FINISHED；保持勝方七手 | FR-005/006/016；B2、Store.play |
| 相同棋步並發 | 一手，以同 A、同 UUID、同欄同手數送兩次 | 兩份同棋步收據；實際一顆、換手一次 | SC-003；B2、Store.play，moves／savedGame 只讀 |
| 不同命令競逐同手 | A 用兩個 UUID 選不同合法欄 | 只確認一手，次序無保證 | FR-005/016；B2、Store.play |
| 連四四方向 | 直、橫、兩個斜向各一組，最後一手前沒有連四 | 各自 connect_four 及正確勝方 | FR-006；OnlineRoom.play、B2、F2 |
| 第 42 手連四 | 對手前 41 手未贏，最後一手連四 | connect_four 優先於 draw | FR-006；OnlineRoom.play、B2 |
| 第 42 手無連四 | 前 41 手與最後一步均無連四 | draw，無勝方 | FR-006；OnlineRoom.play、B2 |
| 舊狀態晚到 | F2 先收到同房 revision 9 有 2 手，其後才收到 revision 8 有 1 手 | DOM 保留 2 手與新回合 | FR-004；F2；API 合約規定 revision |
| 異房回應 | F2 當前房收到另一房較高 revision | 保留當前房、棋盤、手數 | UI §3.4；F2 |
| 同機雙人 | 進入同機模式，紅黃各在第 1 欄下一手 | 自下堆疊，依紅黃回合輪替 | FR-017；F1 |
| 人機 | 選人機，玩家下第 1 欄 | 電腦走一手後交回，期間停用額外玩家落子 | FR-017；F1 |
| 外觀 | 線上房開局 | 背景 #0B1630、紅 #F76472、黃 #FFD15C、系統 sans-serif | FR-018；UI §2 |
| 雙頁／延遲 | 獨立分頁建房、準備，欄 1、2 交替七手；首次成功 HTTP 回應起算 | 同房同局與贏家；對手在 2 秒內顯示該手與新回合 | SC-001/002、NFR-001；F1/F2/B3 |

## 期限、寫入者與重啟候選

- 時序組 X：B 在 T 最後在線；A 在 T+26 秒同步，因此於 T+30 秒時 A 在線且具資格。以小華先手且 B 已下第一手的棋局，A 才是有效當前玩家。X 的界線前、等於、忽略錯誤直到下一次同步三個觀察時點分開。時間到後的目標操作前不可用同步觀察，會寫入逾時。
- 時序組 Y：B 在 T 最後在線；A 在 T+10 秒最後在線。於 T+30 秒，B 到期，A 離線但自己的期限未滿；T+40 秒兩人皆到期。於 T+10 秒的同步允許房間先進 paused。
- 時序組 Z：兩人皆 T 最後在線。T+30 秒即作廢。
- 寫期間的干擾：B3 `sync`、定時評估、B2 `moves`、B3 `leave`、B4 POST `messages` 都要比較同一效果。其他分頁背景同步也會同時更新最後在線。Store 的 `members(roomId)`、`moves(gameId)`、`savedGame(roomId)` 是只讀，可作首讀；B4 GET `messages` 只讀訊息。公開 Store 可從 test JDBC 建構，不啟動 HTTP 即沒有該 Spring 排程。HTTP 參考啟用 online profile，未證明控制排程次序。OnlineRoom.evaluate／checkIn 可驗規則但只動領域物件，無持久化或 HTTP 授權。

| 個別候選 | 前提及操作 | 首次觀測與預期 | 依據／候選邊界 |
| --- | --- | --- | --- |
| 5 秒前 | B 自 T 沉默至 T+4.999999 秒；A 同步 | playing，B online | FR-009；B3 sync、Store.sync、OnlineRoom.evaluate/checkIn；排程亦能評估 |
| 恰 5 秒 | B 到 T+5 秒；A 同步 | paused，B away，棋盤不動 | FR-009；同上，F3 |
| 5 秒後 | B 到 T+5.000001 秒；A 同步 | paused，B away | FR-009；同上 |
| 暫停拒絕 | A 在線且輪到 A，B away，A 送正確手數與欄 | GAME_PAUSED；步序與 A 時間不變 | FR-009/010；B2、Service.play／Store.play；Store.members/moves 首讀 |
| 期限內返回 | X 的 B 在 T+29.999999 秒 sync | 同席且 playing，B 時間更新，原盤原回合 | FR-010/011；B3／Store.sync／checkIn；F3 |
| 期限內單邊返回 | Y 的 A 在 T+28 秒同步，B 仍 away 但未逾期 | A 續期，仍 paused，B 時間不變 | FR-010；B3、Store.sync |
| X 邊界逾期者同步 | B 恰 T+30 秒送 sync | 200，B canAct=false、房 finished，A timeout 勝，B 時間仍 T；首讀 savedGame | FR-010；B3／Store.sync；排程及其他命令可先判但不能代 B 續期 |
| X 越界逾期者同步 | B 於 T+30.000001 秒送 sync | 同 X 邊界逾期者結果 | FR-010；同上 |
| X 在線者同步 | A 於 T+30 秒送 sync | A timeout 勝並持久，不能給 B 續期 | FR-010；B3／Store.sync／evaluate、排程競作 |
| X 在線者落子 | A 當前席送第 2 手第 3 欄 | 拒絕；A timeout 勝保存；盤面、手數、兩席時間不變 | FR-005/010；B2／Service.play／Store.play；savedGame/moves/members 首讀 |
| X 逾期者落子 | B 改為當前玩家再送正確第 2 手 | RECONNECT_EXPIRED；A timeout 勝保存；B 時間和盤不變 | FR-010；B2／Service.play／Store.play；首讀同上 |
| X 在線者離開 | A 於 T+30 秒送 leave | 終局 A timeout 勝；有效離開釋位，不能判 B 因認輸獲勝 | FR-008/010；B3／Service.leave／Store.leave；savedGame/members 首讀 |
| X 逾期者離開 | B 於 T+30 秒送 leave | RECONNECT_EXPIRED；A timeout 勝，B 不釋位、時間不續 | FR-008/010；B3／Service.leave／Store.leave |
| X 在線者發訊 | A 於 T+30 秒送「你好」 | A timeout 勝先保存；有權終局席的合法訊息追加一次；兩席時間與步序不變 | FR-010/012；B4 POST；B4 GET 與 savedGame/members 首讀 |
| X 逾期者發訊 | B 於 T+30 秒送「你好」 | RECONNECT_EXPIRED；A timeout 勝，無新訊息或續期 | FR-010/012；B4 POST；同上 |
| Y 逾期者同步 | B 於 T+30 秒送 sync | 200、canAct=false、paused、in_progress；B 不續期 | FR-010；B3／Store.sync |
| Y 有資格者同步 | Y 到 T+30 秒先由 A 送 sync | A 的同步才使 A 在線而獲 timeout 勝；先保存 | FR-010；B3／Store.sync，已離線的 A 直接送其他命令不能複製此效果 |
| Y 有資格者落子 | A 是當前席，在 T+30 秒送正確第 2 手 | GAME_PAUSED；兩席時間、步序及 in_progress 維持 | FR-009/010；B2／Store.play（兩角色中 A 仍具資格但 away），禁止先 sync |
| Y 逾期者落子 | B 是當前席，在 T+30 秒送正確第 2 手 | RECONNECT_EXPIRED；等待維持、兩席時間及步序不變 | FR-009/010；B2／Store.play；不得以錯玩家測試 |
| Y 有資格者離開 | A 在 T+30 秒送 leave | paused 的 A 仍具資格主動認輸；B resignation 勝；A 離開不視為返回 | FR-008/010；B3／Store.leave；savedGame 首讀 |
| Y 逾期者離開 | B 在 T+30 秒送 leave | RECONNECT_EXPIRED；仍等待，B 不釋位不續期 | FR-008/010；B3／Store.leave |
| Y 有資格者發訊 | A 在 T+30 秒送「你好」 | 訊息可送；房仍 paused，A 未續期，無 timeout 勝 | FR-009/010/012；B4 POST；GET、savedGame、members |
| Y 逾期者發訊 | B 在 T+30 秒送「你好」 | RECONNECT_EXPIRED；仍等待、未續期、無新訊息 | FR-010/012；B4 POST；只讀同上 |
| Y 對手之後到期 | 無有效 A 返回至 T+40 秒，任一原席 sync | 保存 void，無勝方、不續期 | FR-010；B3／Store.sync 或 assessRooms 可先判；F3 |
| Z 同時到期 | 同時到 T+30 秒，分別由 sync／當前席 moves／leave／POST messages 觸發 | 保存 void；sync 只讀，其他逾期命令遭拒；首讀 savedGame | FR-010；各命令候選與排程，獨立驗證可行性待反查 |
| 無請求定時暫停／裁定 | X/Y/Z 推時間且無客戶端操作 | 排程按同門檻暫停或保存 timeout／void；只讀首讀不可自修 | plan B3、FR-009/010；Store.assessRooms 或 Spring 定時聲明；savedGame 只讀不帶房狀態 |
| 不同先後的已確認終局 | 先完成合法連四／認輸／timeout／void，再到期、sync、leave 或重送結束命令 | 既有結果及勝方不改；不會再加棋步 | FR-006/008/010/016；B2/B3、Store.play／leave／sync／assessRooms |
| 主動離開重送 | A 未逾期離開認輸，送相同留存 UUID | 原收據，room null，勝方仍 B | FR-008/016；B3／Store.leave |
| 計時保存失敗 | 定時或同步交易保存裁定遇資料存取錯誤 | 回滾，原在線時間和進行中結果；之後另一次恢復正常 | plan B3；Store.sync／assessRooms，需可信控制故障點 |
| 重整同頁 | 原頁 B 在小於 30 秒重整並返回，另一頁有效 | 原房原位、已確認步序、回合；房外只有房碼不能接管 | FR-011、SC-004；F3／B3 |
| 重啟 | 停 HTTP，保留同一 MySQL，於期限內重開，原憑證返回 | 原房、原位、棋步、結果；到期重啟用原時間 | FR-010/011/015；B3／Store 首讀 |
| 離房後讀取 | A 主動離開後用同憑證 sync | ROOM_FORBIDDEN；不能把退出當斷線 | FR-011；B3／Store.sync |
| 房外讀取 | C 有房碼及自己的憑證但無席 | 403；不暴露盤面、消息或會員 | FR-011/013/016；B3、B4 GET；房碼作 join 也不能接管 |

## 聊天候選

| 個別候選 | 前提及操作 | 首次觀測與預期 | 依據／候選邊界 |
| --- | --- | --- | --- |
| 1、99、100 碼位 | 已知有權玩家分別送 1、99、100 個「好」；另送 100 個「😀」 | 碼位界內可寫；收據、原文字與暱稱正確 | FR-012/013；B4 POST/GET |
| 空與純空白 | 分別送空字串及兩個空格 | 拒絕；純空白用 MESSAGE_BLANK；舊列表不變 | FR-013；B4 POST/GET |
| 101 碼位 | 送 101 個「好」，另驗 101 個「😀」 | MESSAGE_TOO_LONG；舊列表不變 | FR-013；B4 POST/GET |
| 文字原樣 | 送 `<b>將軍</b>` | GET 保留原字串；F4 顯示文字，無 b 元素 | FR-014；B4/F4 |
| 房外寫 | C 持自己憑證與房碼，送「你好」 | 403 ROOM_FORBIDDEN，無新訊息 | FR-013；B4 POST，GET 只讀取證 |
| 房外讀 | C 讀有文本的房及送 sync | 各依其合約 403，回應無訊息 | FR-013、SC-005；B4 GET／B3 sync |
| 同一發訊重送 | A 同 UUID 同文字兩次，含並發 | 原收據與一個序號，列表只加一次 | FR-016；B4 POST/GET |
| 兩人並發不同訊息 | A「你好」與 B「將軍」同時發 | 恰兩則、總序唯一、兩席讀到同序；不規定誰先 | FR-012/016；B4 POST/GET |
| 有序復原 | A「你好」，再 B「將軍」，重整 B，另組重啟 HTTP | 1、2 及原發訊者；棋盤及回合原值，重啟同序 | FR-012/015、SC-004；F4/B4 GET/B3 |
| 待機、對局、終局聊天 | 原席各於 waiting、playing、finished 送合法訊息 | 三種狀態可送；對局棋盤、回合與終局結果維持 | spec Assumptions、FR-012；B4 |
| 第一與第二則訊息之間落子 | 對局內兩人交錯發訊與合法落子 | 訊息順序由 DB 確認；合法棋步只受落子改變 | FR-012/016；B2/B4 |
| 讀取不續期 | B 最後在線 T，T+10 秒以合法原憑證 GET | 列表照常，B 時間仍 T；只讀不先更新房間 | FR-010；API GET；Store.members 首讀時間 |
