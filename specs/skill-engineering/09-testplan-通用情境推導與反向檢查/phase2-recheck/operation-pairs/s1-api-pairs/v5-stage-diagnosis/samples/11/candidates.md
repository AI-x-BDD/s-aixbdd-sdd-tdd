# 四子棋線上雙人對戰情境候選

規劃輸入位於 `specs/001-connect-four-online/`。以下 S、P、C、D、U、R 依序指該目錄的 `spec.md`、`plan.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`、`research.md`。同一房內 A 是小明，B 是小華，C 外客稱小美。所有輸入以公開操作建置，身分由獨立分頁取得。下表為合併前候選。

## 語意檢查

S FR-010 與 C info.description 明定到期不取決於排程。於相同房間、同一發起者與時間，處理方可在房鎖中先辨認時限再拒絕命令，也可在回應前的同一交易完成時限處理並回拒。兩者回應時的必要結果相同。只回拒、待排程再保存的路徑不符合 C。FR-005 保護拒絕落子時的棋盤與手數，FR-010 裁定適用於結果。FR-008 與 C leave 只讓仍具資格的玩家認輸，且已裁定後離房不改判。FR-012 保護聊天不落子、不換手。C messages POST 同樣受獨立時限約束。只有 sync 確認在線，GET messages 不續期。必要業務斷言可決定。多項違規同時成立時的優先錯誤細節不影響必要斷言，測試固定其餘合法條件，遇到同時明定的拒絕原因只斷言拒絕以及應保存狀態。

## 房間、行棋與畫面

| 候選 | 前提與輸入 | 首次觀測與不同結果 | 依據與公開候選 |
| --- | --- | --- | --- |
| H01 | 新 A 開房「小明」 | 201、非空房碼、唯一有效席位 | S FR-001，C create、D D1。UI、HTTP、service.create、store.registerRoom。同名 store.createRoom 只做資料準備 |
| H02 | H01 回應遺失，憑證及 operationId 不變重送 | 原 roomId、memberId、收據 | S FR-016、C create。HTTP、service.create、store.registerRoom |
| H03 | H01 空席，B 用有效碼及「小華」加入 | 201、同房兩席 | S FR-001～002，C join。UI、HTTP、service.join、store.joinRoom。addMember 略過准入 |
| H04 | 輸入不存在的房碼 | 404 ROOM_NOT_FOUND，原房席位不變 | S FR-002、C join，同 H03 |
| H05 | 房間已關閉，第三人持舊房碼加入 | 404 ROOM_NOT_FOUND、不可接管 | S FR-002/007、C join/leave，同 H03 |
| H06 | 等候房第二席已滿，第三人用新憑證加入 | 409 ROOM_FULL、仍兩席 | S FR-002、C join，同 H03 |
| H07 | 單一空席同時收到 B、C 的加入 | 只有一次 201、共兩席，另一請求 409 | S FR-002/016、C join、D D1，同 H03；不預設贏家 |
| H08 | B 確認加入後重送相同 ID | 原席原收據、不出現新席 | S FR-016，C join，同 H03 |
| H09 | B 重用原 ID 改輸入；C 改用自己的憑證及 B 的 ID | B 409；C 得依自身權限，不獲 B 原收據 | S FR-016，C info/join、D D1，同 H03 |
| H10 | 兩席時只有 A 確認準備 | A=true、B=false、game=null | S FR-003，C ready。UI、HTTP、service.ready、store.ready；createGame 可建棋局但略過準備 |
| H11 | A 已準備，B 準備且雙方重送；再以控制抽籤驗兩位均可先手 | 每房一局 6×7 空盤、兩人同一先手 | S FR-003/016、C ready、D D2，同 H10 |
| H12 | B 已就緒，A 離開；小美用相同房碼加入 | 清除 B 的 ready、釋一席、不開局 | S FR-007、C leave。UI、HTTP、service.leave、store.leave；sync 可改在線，不能釋位 |
| H13 | 等候房最後一人離開後重送 | 關房舊碼失效、原收據 room=null | S FR-007/016、C leave/join，同 H12 |
| G01 | 當前 A 落第 1 手第 3 欄 | 棋子落底、1 手、B 行棋 | S FR-004～005、C moves。UI、HTTP、service.play、store.play、domain.play；addMove 只寫資料 |
| G02 | 第 3 欄已有棋，B 落第 2 手同欄 | 棋子在第 2 列，2 手 | 同 G01 |
| G03 | B 在 A 回合試合法欄與手數 | WRONG_TURN，棋步與結果不變 | S FR-005、C moves，同 G01 |
| G04 | A 用合法欄提交過時手數或別局 ID | STALE_TURN，棋步與結果不變 | S FR-005、C moves，同 G01 |
| G05 | 當前玩家向填了 6 格的欄再落 | COLUMN_FULL，棋步、盤、結果不變 | S FR-005、C moves，同 G01 |
| G06 | 當前玩家選 0 或 8 欄，並比較 1、7 邊界 | INVALID_COLUMN，合法邊界成功 | S FR-005、C moves，同 G01 |
| G07 | 一手已確定直連四後以新 ID 落子 | GAME_FINISHED，原勝方不變 | S FR-005/006/016、C moves，同 G01 |
| G08 | 相同手數、同一合法玩家與相同 ID 同時送兩次 | 同一收據、一顆棋、一次換手 | S FR-016/SC-003、C moves、D D2，同 G01 |
| G09 | 同一時點同一手以兩個 ID 送不同欄 | 只提交一手；另一個拒絕；不固定勝出欄 | S FR-005/016、C moves、D D2，同 G01 |
| G10 | 直連四；橫連四；兩種斜向各自最後一手 | 四種方向獨立斷言 connect_four 與正確勝方 | S FR-006，C moves，同 G01 |
| G11 | 無連四滿盤；最後一手同時滿盤且連四 | draw、winner=null；另一盤 connect_four | S FR-006、Assumptions，C moves；domain.play 可直接算規則，HTTP 驗整合 |
| G12 | 先收本房 revision 9 再收 8；再收外房更大版本 | 畫面保留本房第 2 手與行棋者 | S FR-004、C revision、U §3.4；畫面／公開狀態協調，後端不能驗呈現 |
| G13 | 雙前景頁從建房準備到 1、2、1、2、1、2、1 | 同房、空盤、步步交替、最後同勝方並鎖盤 | S US1 Independent Test、SC-001；完整瀏覽器路徑 |
| G14 | 同機連點兩欄；人機玩家一手；線上畫面 | 原模式規則；深藍、紅黃、system-ui 及各欄可操作 | S FR-017～018、U §2/4，畫面 |
| G15 | 本機雙前景帶真後端/DB，落子回應確認至對手見棋與新回合 | 單次 ≤2 秒，沿用 G13 各手 | S NFR-001/SC-002、U F2、R §2/4，畫面與確認時點 |

## 時限、角色與干擾候選

起始時間 t0 = 2026-12-13T00:00:00Z。表中到期席 A 的時間戳為 t0，B 輪次用先手/合法一手安排。單一到期而 B 在線時，B 在 t+29 同步；若 B 尚可返回但離線，在 t+10 同步；若兩人同到期，兩者最後在線均 t0。這些前提以同一隔離真資料庫、合法原憑證建立。公開查證首選 store.members 與 store.savedGame 的 SELECT 摘錄。同步、背景評估、到期命令皆可另寫結果。時間固定本身無法排除排程。

| 候選 | 相同前提下改一條件／輸入 | 首次觀測或應保持的結果 | 來源及已知邊界 |
| --- | --- | --- | --- |
| T01 | A 靜默 4.999 秒／5 秒；B 在線，於門檻兩側分別嘗試合法當前落子 | 門檻前增一手；恰好門檻拒絕、棋步不變及暫停 | FR-009，C moves/sync；HTTP、service.play、store.play；domain.evaluate 只計算；sync、評估可先改暫停 |
| T02 | A 在 29.999 秒／30 秒以原憑證 sync，B 在線 | 期限內 A 續期恢復原局；期限到 A 只讀且不續期，B timeout 勝 | FR-010～011；HTTP、service.sync、store.sync；domain.checkIn 可單驗規則、無交易；無其他續期操作 |
| T03 | B 在線且當前合法輪次，A 到期；B play | 命令拒絕，回應時已保存 timeout(B)，盤、手數與最後在線不變 | FR-005/010/016、C info/moves；HTTP、service.play、store.play；evaluate/assessRooms 非同操作者 |
| T04 | A 本為當前玩家但恰到期，B 在線；A play | 拒絕，保存 timeout(B)，不續期及不落子 | 同上；與 T03 分別辨識錯誤發起者 |
| T05 | B 已離線但尚有期限，A 到期；到期的 A 與尚可返回的 B 各自正確輪次 play | 皆拒絕且繼續等待，無結果覆寫、無續期 | FR-009～010；同 T03；B 不以落子返回 |
| T06 | 雙方同到期，A 正確輪次 play | 拒絕並保存 void，原步不變 | 同 T03；store 的直接候選須同角色、合法輪次及提交 |
| T07 | B 在線，A 到期；A leave | 拒絕，不能判為認輸或釋位，已保存 timeout(B) | FR-008/010/016、C info/leave；HTTP、service.leave、store.leave；domain.resign 跳過資格及保存 |
| T08 | B 在線，A 到期；B leave；比較 t+29.999 的同合法 leave | 到期後保留 timeout(B)，到期前為 resignation(A) | 同 T07；若先讓 sync/排程完成將掩蓋 leave 先認輸錯誤 |
| T09 | A 到期，B 離線仍有資格；A leave／B leave | 前者拒絕並維持等待；後者仍具資格，認輸判 A 勝；兩者皆不得續期 | C leave 的暫停分支，FR-008/010；同 T07；不同角色分案 |
| T10 | 兩人同到期；A leave | 拒絕且保存 void，不能判認輸 | 同 T07 |
| T11 | B 在線、A 到期；A sendMessage「你好」 | 拒絕零新增，回應時已保存 timeout(B) | FR-010/012/013、C info/messages；HTTP/畫面；未有公開 service/store 訊息寫入證據，GET 只能查訊息 |
| T12 | B 在線、A 到期；B sendMessage「你好」；比較尚未到期 | B 有權聊天，時限到須保存 timeout(B)，盤與最後在線不變 | C messages 與終局可聊天；同 T11 |
| T13 | A 到期，B 離線仍有資格；A／B sendMessage「你好」 | A 拒絕、B 可聊天但不續期，仍等待 | FR-010/012/013、C messages；同 T11 |
| T14 | 兩人到期；A sendMessage「你好」 | 拒絕零新增、保存 void | 同 T11 |
| T15 | A 到期、B 在線／離線有資格／也到期；原 A sync | 依序 timeout(B)／維持等待／void；A 不續期 | FR-010/011、C sync；HTTP、service.sync、store.sync、domain.checkIn；看似 read 的 sync 是寫入者 |
| T16 | A 已到期，B 尚離線有期限；B 於恰好自身 30 秒前回來 vs 正好到期才回來 | 前者 B 勝，後者 void；過期 A 或 B 都不改終局 | FR-010、C sync；同 T15 |
| T17 | 不送玩家請求，在 5 秒／A 到期對手在線／一到期另一仍離線／兩到期明確觸發一次評估 | 暫停／timeout／等待／void，各時點只保存應有結果且不續期 | P B3、C info、D D3、R §3；scheduler 及 store.assessRooms；domain.evaluate 無保存 |
| T18 | 同房終局先由連四（或逾時）確認，事後 A／B 重新同步、離開、聊天或定時評估 | 原終局與勝方不變 | FR-006/008/010/016，C info/leave/sync；每種是潛在寫入者，唯讀 store 首次快照 |
| T19 | 有效首手已提交後重新開服務仍在期限；原憑證與只有房碼分開 | 原席盤可復原；外客不得取代 | FR-011/015，C sync/join、R §4；HTTP/瀏覽器；store.savedGame 只能核對儲存 |
| T20 | 受保護命令傳輸中斷後用同 ID 重送／兩命令競爭終局 | 已完成的收據可重播；終局一次；合法交錯只驗唯一結果 | FR-015/016、D D1/2，C info；須先辨認已提交，不以先放行推定先提交 |
| T21 | 定時評估寫入資料有錯 | 回滾且不續期，後續合法同步或評估依原時戳補裁 | P B3；同一交易要求已知；尚無可控制中斷的公開能力 |

## 聊天候選

| 候選 | 前提與輸入 | 觀測與預期 | 依據及候選 |
| --- | --- | --- | --- |
| M01 | 開局盤內 A「你好」、B「收到」 | GET 與兩頁順序 1、2；正確暱稱；棋步、回合不變 | S FR-012/015，C messages、D D4；UI／HTTP POST，GET 只讀 |
| M02 | 同房重送 A 同 ID 與同文 | 只一筆、同 sequenceNumber、原收據 | S FR-016、C messages；同 M01 |
| M03 | 同房新 ID 同時發送 | 兩個序號恰好 1、2、GET 一致，順序依實際序號 | S FR-012/016、C messages、D D4；同 M01 |
| M04 | 先有合法訊息，外客 GET、POST | 403 ROOM_FORBIDDEN，不洩漏且無新筆 | S FR-013/SC-005、C messages；HTTP 保護直接呼叫；UI 仍需驗房外頁 |
| M05 | A 發兩空格、100、101 個 Unicode 碼位 | 空白拒絕；100 成功、101 拒絕；失敗不更動舊清單 | FR-013、C messages；同 M01 |
| M06 | A 發 `<b>將軍</b>` | GET 與 UI 同原文、畫面無 b 元素 | S FR-014、C messages、U §5 |
| M07 | 雙頁發兩則含純文字再重整，另開第三頁 | 復原原順序/暱稱/棋局，外頁零訊息 | S US3 Independent Test、FR-015、SC-004/005；真整合路徑 |
| M08 | 終局後合法席位送字 | 原結果、勝方與步數不變；訊息順序接續 | S Assumptions、FR-012、C messages |
| M09 | 授權 GET 前後查最後在線 | GET 只讀；不能視為續期。到期方的 GET 細部可見範圍未由合約逐狀態列明 | C GET messages、FR-010、D D3 |

各表中的替代入口都依 R §2–4 的宣告列出。所列 service、store、domain 皆為參考宣告或待建邊界，除 SELECT 摘錄外無可執行行為證據。命令的 HTTP 真整合仍需保存，較小邊界不能據以宣稱路由、實際憑證授權及前端已接通。
