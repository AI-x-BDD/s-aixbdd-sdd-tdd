# 四子棋線上雙人對戰候選情境

來源路徑相對專案。規格 S＝`specs/001-connect-four-online/spec.md`，合約 H＝同目錄 `contracts/openapi.yaml`，資料 D＝`data/data-model.dbml`，畫面 U＝`ui/plan.md`，能力 R＝`research.md` §2–4。時間 T＝2026-12-13T00:00:00Z，甲小明、乙小華、丙小美，各有獨立憑證。對局由甲先手，除明列交換先手的案例。候選保留各自的前提、時序及結果，待後續整併。

## 語意檢查

- S FR-005 與 H playMove 共同保護被拒落子的棋步與手數。S FR-010、H info.description 明定獨立裁定可改結果，落子、同步、離房或發訊息在回應前須完成應有裁定及保存，與操作本身是否成功無關。D 終局不可改寫。先看舊在線時間；只有原身分、未到期的 sync 可續期。兩席同為逾期即作廢，對手在線即勝，對手仍離線但有期限時等待。
- S FR-008、H leaveRoom 明定有資格的成員可在暫停時認輸。到期評估若已確定終局則只允許合資格離開且維持裁定；對手仍可返回時先保留等待，若有資格者主動離房才以認輸定案。離房本身不代表返回。
- H 重送條款同時保留原 HTTP 狀態及收據，快照按目前權限和狀態另算。不同請求摘要衝突。拒絕代碼按單一失敗條件驗證。H GameSnapshot 允許暫停保留原回合，斷言鎖盤而不額外要求回合欄位清空。到期原身分可同步唯讀取得裁定，房外身分不能。
- S FR-012–015、H listMessages、sendMessage、U §5 定義原文字、順序、權限、不動棋步及 Unicode 碼位邊界。必要結果可判定。錯誤文案依 U 或只比行為。

## 邊界與能力

| 候選 | 角色與證據 |
| --- | --- |
| F1–F4 | U §3–5 的使用者入口，透過 HTTP。整合檢驗畫面與真憑證，可暫停兩頁請求或延遲特定回應。背景排程獨立。 |
| B1–B4 HTTP | H 的建房、加入、ready、moves、sync、leave、GET/POST messages。保有傳輸與 Bearer 驗證。sync 會評估及續期，GET messages 依 H 只讀聊天。 |
| Service | R §3 與 `reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java.txt` 宣告 create/join/ready/play/leave/sync 保留原 Authorization。完整建構與排程隔離未證。宣告未含聊天寫入。 |
| Store | R §3 與 `reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt`。registerRoom/joinRoom/ready/play/leave/sync 接 tokenHash 或身分輸入，保留持久交易能力。直接建構 Store(Connections) 可配合同一測試容器且不啟動 HTTP context。members、moves、savedGame 為 SELECT 證據，不會補寫。 |
| 規則 | R §3、`reference/connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java.txt` 的 play、resign、finish、evaluate、checkIn、snapshot；只能證明盤面判定及時間規則，無 Bearer 或持久交易。 |
| 其他寫入者 | plan B3 與 R §3 的定時評估、Store.assessRooms，可補寫判定但無原命令角色。Store.createRoom/addMember/createGame/addMove 是低層寫入，略過部分准入、收據或行棋效果，不作業務命令等價替代。Clock 凍結不等於停排程。 |

## 准入、行棋、保存與畫面

| 情境及相同前提／操作 | 預期與首次觀察 | 執行候選／另可影響觀察 |
| --- | --- | --- |
| 空庫，甲建房並同一操作重送 | 同一房碼與席位及收據，無第二房；回應與 members | F1、B1、Service.create、Store.registerRoom；createRoom 缺收據 |
| 甲已建房，乙加入並重送原操作 | 同原席位與收據，兩有效席；回應與 members | F1、B1、Service.join、Store.joinRoom；addMember 缺准入 |
| 甲等候，乙、丙不同身分搶末席 | 只一個成功，另一個 ROOM_FULL，members 兩席 | F1、B1、Service.join、Store.joinRoom；控制互斥結果，無需指定贏家 |
| 房滿／未知房碼／最後一人離開後舊碼 | 第三人拒絕，房滿或找不到原因；回應及 UI | 同加入；close 經 F3、B3、Service.leave、Store.leave；補位前先觀察 |
| 甲已準備，乙等候時離開，丙補位 | 刪除乙的有效席、甲準備清除，丙加入仍等候；members 首讀在丙加入前 | F3、B3、Service.leave、Store.leave；後續加入或準備可掩蓋 |
| 兩席先後、同時 ready，第二席重送 | 一局、空盤、先手屬兩人；savedGame 首讀與 HTTP 收據；兩個可控抽籤值 | F1、B1、Service.ready、Store.ready；createGame 不驗準備 |
| 相同憑證和 operationId 換輸入、動作或目標 | 拒絕衝突；原有效資料仍在且另一目標無異動 | B1/B2/B3/B4、已宣告之 Service、Store；同鍵跨房競態只提交一邊 |
| 合法第一手欄 1，第二手同欄 | 由底往上第 1、2 格，手數遞增且切換；HTTP 和 moves | F2、B2、Service.play、Store.play、規則 play；addMove 不是等價 |
| 第一手同操作同時送兩次／回應遺失重試 | 只一顆、只換手一次、原棋步收據；moves 首讀 | 同合法落子；晚到重送與後續同步會刷新快照但不能重寫棋步 |
| 乙錯輪、甲錯手數或棋局、欄 0/8、滿欄、終局後 | 各自拒絕，盤／棋步／手數／結果不變；錯輪固定其他資格；越界獨立於期限 | 同落子；先用 savedGame/moves，後讀同步快照 |
| 七手直、橫、兩斜、42 手無連四、42 手連四 | 勝、和或滿盤勝；首讀棋步與結果，雙頁鎖盤 | F2、B2、Service.play、Store.play、規則 play；finish 可寫結論但無落子 |
| 先回新版再晚到舊版或異房快照 | 新棋盤、手數及回合維持；首讀在下一輪同步前 | F2 及真 B3 回應；B3 發送快照，不能驗 UI 套用 |
| 同機、人機、線上配色與字體 | 同機輪替、人機完成應手並可返回，深藍紅黃及系統字體 | F1/F2；既有 AI 策略細節缺宣告 |
| 雙頁本機無人為延遲，合法第一手 | 2 秒內對手畫面同手及易手，單次可斷言 | F2/B2/B3，HTTP 到畫面；不能以端點延遲替代 |

## 期限、續局、終局歸因

下列對局先由甲在 T 落欄 1，輪到乙。除另標更新時間，甲最後確認 T；在線對手指 T+29 秒同步過的乙，仍可返回的離線對手指最後確認 T+2 秒的乙。交換角色時另建同樣棋局，由抽籤與棋步使欲測角色通過輪次或會員資格。所有首讀在下一個命令前。

| 情境 | 觀測與斷言 | 寫入候選及干擾 |
| --- | --- | --- |
| 甲 T+4.999999、T+5、T+5.000001 秒，乙已在線並同步 | 門檻前 playing，達門檻及之後 paused；乙合法輪次落子拒絕且保存棋步不變 | B3/F3、Service.sync、Store.sync、evaluate/checkIn；排程可先暫停，moves 只讀 |
| 甲 T+29.999999 秒原頁返回，乙在線 | 甲同席可續期並恢復，盤仍一手、乙回合；members 讀存在的甲時間 | F3/B3、Service.sync、Store.sync、checkIn；其他 sync 可先續期或恢復 |
| T+30 秒，甲到期，乙在線；分開由甲或乙觸發 | 保存 timeout 乙勝；甲不續期，乙的合法 sync 可續期。其中 move 固定觸發者有當前輪次，leave、chat 皆用有效 body 與新操作 ID | F2–F4、B2–B4，各自 Service.play/sync/leave、Store.play/sync/leave；聊天無已證等價下層入口。排程或任何受影響命令可先裁定，members、savedGame 首讀 |
| 甲到期，乙最後確認 T+2，T+30 時仍離線；以甲／乙各自發出非 sync 命令 | 維持 paused、無勝方，不刷新截止；甲命令拒絕，乙合法 leave 依資格判認輸、乙合法 chat 可送出、乙落子因暫停拒絕。乙先 sync 則判乙逾時勝 | 同各操作；不可用乙 sync 觀察「仍離線」前提，members/savedGame 首讀 |
| 甲已到期，乙來不及返；T+32 恰好雙方都到期及之後 | 結果 void，無勝方，兩邊時間不更新；分別觸發 move/sync/leave/chat | 同各操作；schedule、其他命令可先作廢；members/savedGame 首讀 |
| 甲、乙均未到期但一席暫離，由仍具資格的甲／乙各測 leave | 認輸、對手勝、棋步不動，原收據可重播 | F3、B3、Service.leave、Store.leave、resign；另一方離開及期限評估會改終局 |
| 終局已確定後遲到／重送 | 合法重讀或原收據；終局、勝方和棋步不變 | B2/B3/B4、各已知 Service/Store；任何先行寫入皆不得覆蓋終局 |
| 暫離後原頁重整／原 DB 重啟，房碼持有者另試 | 同房、原座位、原棋局與盤及已確認結果，房外不能取回 | F3/B3、Service.sync、Store.sync；R §4 重啟用同一容器，期限由絕對時間計算 |
| 定時評估無使用者命令 | 依 T+5 暫離、T+30 單邊裁定或雙方作廢；存取失敗後不留半套資料，下一次按原時刻判 | Store.assessRooms(Clock)、scheduler 呼叫之 Service assessRooms、evaluate（規則）；首次無副作用 read，下一次評估可補寫；故障時點及排程控制待證 |

## 聊天

| 情境 | 觀測與斷言 | 候選及干擾 |
| --- | --- | --- |
| 等候、對局、終局各一則，兩席先後發「你好」「輪到你」 | GET 和雙頁順序一致，發訊者及原文正確；對局盤和回合不變 | F4、B4 POST/GET、B3 sync 可攜訊息但可改期限；沒有查證的 Store 聊天寫入 |
| 99/100/101 個「🟡」，兩空格 | 99/100 保留原字，101 及純空白拒絕；錯誤後既有清單完整 | F4/B4，前端可先驗，HTTP 仍驗伺服器；GET 首讀 |
| 丙有房碼且無席位，讀與寫各一次 | 403，回應無房內訊息，原清單不變 | B4 GET/POST、F4 可驗提示，B3 僅驗快照權限 |
| 原樣文字 `<b>將軍</b>` | DOM 文字恰為輸入，無格式化節點 | F4 與 B4；B4 不能證明文字節點 |
| 同操作並送／丟回應後重試；兩席不同操作競爭次序 | 重送一列及收據；不同操作兩筆各一次且排序一致，不指定誰先 | B4 POST/GET；首讀用 GET，後續新訊息可能遮蔽不當順序 |
| 原頁重整及服務重啟，含一手與兩則既有訊息 | 座位、棋步、結果、兩筆訊息順序及內容與重啟前相同 | F3/F4、B3/B4；Store.savedGame 只取棋局，GET messages 只取聊天 |
