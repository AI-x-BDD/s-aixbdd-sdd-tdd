# 情境與公開邊界候選

## 輸入與語意

規格目錄為 `specs/001-connect-four-online/`。依 spec.md 的 US1～US3、跨故事驗收、FR-001～018、NFR-001、SC-001～005，對照 plan.md 的 12 個介面、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md、techstack.md、research.md §1–4，以及 research.md 引用的 reference/connect-four 後端摘錄。無 notification/plan.md，無既有 testplan.md。下列為選案前的全部情境分類與候選，具體欄位及文案以合約與 UI 為準。

- 剛滿 5 秒進入暫離，滿 30 秒到期，以同步前的最後在線判定。對局只有同步可續期。固定到期席 A、另一席 B、相同既有棋盤與首次請求的觀察點，若 B 在線，落子、離房、同步、發訊息均須在回應前保存 B 逾時獲勝；若 B 暫離但未到期，維持等待，只有 B 的成功同步能讓其返回。若 B 也到期，保存作廢。來源為 spec.md FR-008～011、合約 info.description 與四路由、DBML D2/D3。拒絕落子維持棋步，獨立到期裁定可改結果。離房只在仍有資格且未裁定時判認輸；已裁定後離房不改判。重送已成功的操作只重播原收據，不能再次執行，不能延後應有裁定。
- FR-016 與合約明定，同憑證同操作 ID 同內容重送保留首次收據及 HTTP 狀態，改動作、目標或內容為衝突，成功快照讀當前房間，離房後為空。競爭第二席及相異有效操作只斷言序列化後的不變量。無可見變化時不斷言 revision 增量。
- 錯誤競合以單一違規輸入辨識錯誤碼。現有文件未逐一寫出多重違規的錯誤碼優先序；必要斷言是拒絕及受保護狀態一致。UI 延遲舊快照明定保留同房最新畫面。字數依碼位，合法文字含前後空白及標記符號原樣呈現。獲勝優先於滿盤。
- 本次選案前檢查未發現阻礙必要斷言的語意待決。定時器能否排除屬控制能力問題。合約中聊天會籍及同步逾期可讀範圍遵循各路由明定權限，房外一律零訊息。

## 候選資料與操作

| 情境與可區分的結果 | 執行候選 | 首讀候選與可改寫者 | 依據 |
| --- | --- | --- | --- |
| 空庫建房、首次加入、同憑證重送、不同動作或輸入衝突、不同房競爭同收據鍵、掉回應後重送 | F1、B1 create/join、OnlineRoomService.create/join、OnlineRoomStore.registerRoom/joinRoom；createRoom/addMember 為建前提 | 收據、Store.members；sync 可續期；第二個准入操作可改席位 | FR-001、002、015、016，合約 create/join，D1 |
| 一席空、第二席兩人競爭、滿房、已關閉、進行及終局不能用房碼入房、同憑證新 ID | 同上 join 的各層 | 收據、Store.members；離房、準備會改容量或狀態 | FR-002、007、011、016，合約 join |
| 首席準備、同時第二席準備、重送、已準備以新 ID 送出、原玩家與房外 | F1、B1 ready、Service.ready、Store.ready；Store.createGame 只建棋局 | Store.savedGame/members、快照與收據；ready、leave、sync 或定時可改後續狀態 | FR-003、016，合約 ready、D1/D2 |
| 等候房仍有一席重置、補位、最後一席走後關房、離房重送與不相符憑證 | F1/F3、B3 leave、Service.leave、Store.leave | Store.members；重送收據；新 join 可改席位，先首讀 | FR-007、016，合約 leave/join、D1 |
| 空盤、同欄重力、換手；錯玩家、舊手數、舊棋局、滿欄、0/8、已終局、房外；同 ID 並送、不同 ID 同手、回應遺失重送 | F2、B2 moves、Service.play、Store.play、OnlineRoom.play；Store.addMove 不執行全規則 | Store.savedGame/moves、原收據及回應、F2；sync、排程可裁定，別手可改盤，先首讀 | FR-004～006、016，SC-003，合約 moves，D2 |
| 橫、直、兩斜、滿盤和局、滿盤連四優先；末手與離開及裁定順序 | OnlineRoom.play、Store.play、Service.play、B2、F2；resign/finish 只做局部效果 | savedGame、兩頁、回應；B3 leave、sync、排程可能先裁定 | FR-006、008、010、016，合約 moves/leave，D2 |
| 同房低 revision、異房回應、雙頁落子確認至棋盤與回合顯示、當前方欄控、深藍紅黃字體、同機及人機 | F1/F2 真前端路徑；B2 + B3 真服務；HTTP 回應可安排交付順序 | 畫面、正常 HTTP 時序；背景輪詢可覆蓋錯盤，先查接收後第一次畫面 | FR-004、017、018，NFR-001、SC-001/002，ui §2–5 |
| 4.999 秒、5 秒、稍過 5 秒；在線落子者被暫停、離線落子者不能算返回 | F3、B3 sync、B2 moves、Service.sync/play、Store.sync/play、Store.assessRooms、OnlineRoom.evaluate/checkIn、away | Store.members/savedGame、回傳與 UI；sync、定時可補判，需先讀；OnlineRoom 只證明規則 | FR-009、010，B3、D3 |
| 29.999 秒原憑證返回、5～30 秒雙離及只有一人返回、單人逾期讀回、重整、重啟及只有房碼 | F3、B3 sync/join、Service.sync/join、Store.sync/joinRoom、OnlineRoom.checkIn；assessRooms 不能代替同步 | Store.members/savedGame、同頁 UI；sync 可改期限，先讀 | FR-010、011、015，SC-004，D1～D3 |
| 30 秒 A 到期、B 在線。A 的落子／離開／傳訊息不得生效，A 同步只讀裁定；B 的落子不改盤、B 離開不改判、B 傳訊息仍須適用期限及其本身會籍、B 同步可見勝方。稍過 30 秒同義 | F2/F3/F4、四 HTTP 路由；Service.play/leave/sync；Store.play/leave/sync；聊天無已證實的服務或 Store 入口；evaluate/checkIn、assessRooms 為局部或獨立裁定 | 保存結果優先用 Store.savedGame，房內時點用 members，訊息用 GET messages；對方 sync、排程可補判 | FR-005、008～010、012、016，合約 info/moves/leave/sync/messages，D2/D3 |
| 30 秒 A 到期、B 暫離但仍可回。A 由四入口不能續期；B 落子遇暫停，B 離開依暫停局認輸，B 送訊息不能算返回，B 同步返回後勝。固定 A t0、B t+10、觀測 t+30，另測 B 也滿 30 秒而作廢 | 同一批入口逐一按角色驗證；只有 sync 確認返回；assessRooms 可證明自主等待或終結 | savedGame、members、GET messages、命令回應。savedGame 不讀房間 status，不能單獨證明已提交暫停；sync 可改寫 | FR-008～010、012、016，合約與 D2/D3 |
| 同時到期、等待後第二人到期、已終局再返回、先落子或離房完成 vs 已到期才處理 | 四路由、Service.play/leave/sync、Store.play/leave/sync、assessRooms、OnlineRoom.evaluate/checkIn/finish | 保存狀態、在線時間、回應；第二條路徑可能搶先寫需隔離，終局不可改 | FR-006、008、010、015、016，plan B3、D2/D3 |
| 定時器與同步共用房交易、資料存取錯誤回滾再判 | Store.assessRooms、參考排程委派、B3 sync；其他時間操作也可補裁定 | savedGame/members；獨立 Scheduler 無公開測試控制，唯讀可讀交易結果，需確認有故障注入能力 | plan B3、research §3–4、D2/D3 |
| 聊天送讀雙席、等候／對局／終局、1/99/100/101 碼位、0／全空白、純文字原樣、房外讀寫、重試同收據、同房同時提交與重啟排序 | F4、B4 POST/GET messages；B3 sync 只可取快照且改在線；摘錄無聊天 Store 公開入口 | GET messages 唯讀、回應、Store.savedGame/members；sync、排程、其他發訊成員可改狀態 | FR-012～016、SC-004/005，合約、D4、UI §4/5 |
