# 四子棋情境候選

依 project/specs/001-connect-four-online 的 spec.md、plan.md、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md、research.md §2–4。時間一律以測試時鐘的基準 t=0（2026-12-13T00:00:00Z）計。下列為合併前候選，保留觸發方向與觀測時點。

## 共用公開邊界

- B1 建房、加入、準備 HTTP 及 OnlineRoomService.create/join/ready；D1 registerRoom/joinRoom/ready 可候選帶原身分與操作鍵的資料層比較；createRoom/addMember 只建立資料，不適合驗收據、資格競爭或入房回應。members 首讀席位與在線時間。
- B2 落子 HTTP、OnlineRoomService.play、OnlineRoomStore.play 均為候選命令。OnlineRoom.play/snapshot 是規則候選；createGame/addMove 是基本寫入，無原身分、裁定或操作收據證據。moves/savedGame 可唯讀原盤與裁定。
- B3 同步、離開 HTTP、OnlineRoomService.sync/leave、OnlineRoomStore.sync/leave 是同角色命令候選。OnlineRoom.checkIn/evaluate/resign/finish 可驗規則或任意指定結果，沒有授權、收據及提交能力。OnlinePresenceScheduler → 服務 assessRooms → OnlineRoomStore.assessRooms 可另寫裁定。對同房操作而言，另一頁／同頁輪詢、HTTP sync、Store sync、排程評估、與合法落子／離房／發訊均可能搶先評估；只有同步可續期。members/moves/savedGame 是研究確認的只讀取證。
- B4 GET/POST messages、F4 聊天及原頁重整；GET 為清單觀測與原成員資格測試，無已證據化的服務、Store 或無排程工廠可直接重播訊息。D4 可從正式讀回及跨重啟驗證。HTTP 成功收據或快照對寫入來源的證明有限。
- F1～F4 真雙頁可驗接線、圖文、身分隔離；延後實際同步回應可驗舊 revision。關閉 HTTP context 後只建立 Store 使用同 MySQL 是候選隔離；研究沒有證明服務 constructor 可獨立完整接線，亦無 HTTP context 的排程停用控制。

## 未合併情境

| 情境與同一合法前提 | 觸發與首次觀測候選 | 斷言／區別 |
| --- | --- | --- |
| 小明建房重送、跨房同鍵不同輸入 | HTTP create／service create／store registerRoom，回應、members | 原 201、原收據，衝突不新增房或席 |
| 小華與小美同搶第二席；同一加入重送 | HTTP join／service join／store joinRoom，members、回應 | 恰一勝者、滿房拒絕；同身分同鍵取原席 |
| 已關房、不存在房碼、已成員新加入 | HTTP join、UI；回應及席位 | 關房/不存在拒絕；已在等候房不重占 |
| 小明先準備、小華同時雙送末次準備 | HTTP ready／service ready／store ready，savedGame | 單人仍等候，雙人同一空盤，重播原收據 |
| 等候離房且尚有人、離房重播、最後離房 | HTTP/service/store leave；members、回應，再用房碼驗閉房 | 殘席取消準備、補位、重播原收據／null；空房房碼失效 |
| 合法落子、同手同鍵或不同鍵競爭 | HTTP/service/store play；moves/savedGame | 重力、交替、只增加一手，原收據且不再執行 |
| 非當前、舊手、錯棋局、滿欄、0／8、終局 | 同上；先讀 savedGame，拒絕後立即只讀 | 取得對應拒絕；在兩人仍在線的案例盤與終局保持 |
| 四向連線、滿盤無勝、末格先連四 | domain play、HTTP play、雙頁；snapshot、savedGame | 正確勝者/和局與末手；封盤 |
| 舊版本、異房回應與確認中 | UI／HTTP 延遲；兩頁棋盤與回合 | 舊盤不能覆蓋，只有當前者可選欄 |
| 4.999999 秒與 5 秒 | 小華離線、小明同步或在界線落子；HTTP/service/store sync/play 或 domain evaluate | 門檻前可下、門檻時暫停；看 play 首次提交結果與唯讀盤 |
| 29.999999 秒 A 返回，B 在線 | HTTP/service/store sync、domain checkIn；members/savedGame、快照 | 續期的是 A，盤與手數保留，兩席在線復局 |
| 30 秒 A 同步、B 在線 | HTTP/service/store sync；members/savedGame 首讀 | B timeout 勝、A 無續期；需排除排程與 B 其他操作 |
| 30 秒 A 新落子、B 在線 | HTTP/service/store play；原拒絕與 members/savedGame 首讀 | A 必須拒絕，仍保存 B 勝；盤不變、A 不續期 |
| 30 秒 B 新落子、A 到期，輪到 B | HTTP/service/store play；原拒絕與 members/savedGame 首讀 | 棋局已裁定，B 的合法輪次不會掩蓋終局；B 不續期 |
| A/B 重播本人舊落子 | HTTP/service/store play；原收據、當前快照、members/savedGame | 原狀態碼與原收據、無第二顆、無續期；A 限讀，B 可讀終局 |
| 30 秒 A 新離房；B 最近一次同步在 27 秒 | HTTP/service/store leave；members/savedGame 首讀 | 403，A 保持原席與時間，同一請求保存 B timeout 勝 |
| 同前提 B 於 30 秒離房 | HTTP/service/store leave；members/savedGame 首讀 | B 退出，應先保存 B timeout 勝，無續期 |
| A 到期，B 最後同步在 10 秒；B 於 31 秒直接離房 | HTTP/service/store leave；members/savedGame 首讀 | A 到期當時 B 暫離，B 認輸，A 勝；B 無返回 |
| 同前提 B 於 31 秒落子（輪到 B）或發訊 | HTTP/service/store play、HTTP POST messages；members/savedGame、GET messages | B 落子仍拒，發訊有資格，二者皆不使 B 上線、不產生新裁定 |
| 同前提 B 於 31 秒同步，或一直不回至 40 秒 | HTTP/service/store sync、store assessRooms；members/savedGame 首讀 | 返回時 B 勝；若不回，40 秒作廢；A 的晚回不續期 |
| 錯過 30 秒且觀測時兩人均到期 | B 最後同步 27 秒，58 秒首評；store assessRooms／HTTP sync 首請求；savedGame | 30 秒時 B 在線，故保存 B 勝，不能依 58 秒判雙過期 |
| 雙方同時到期 | 同最後在線時間，30 秒 store assessRooms／HTTP sync；savedGame | 雙方作廢、無勝方 |
| 恢復跨重啟、房碼接管 | HTTP sync/join 與 F3；重啟前後同庫 | 原身分／盤面／結果保留，第三人無權 |
| 發訊房外／空白／99、100、101 碼位／含標記 | HTTP GET/POST、F4；清單及原回應 | 權限、Unicode 邊界、純文字、次序及已存盤不變 |
| 到期新發訊 A、同時 B 在線 | HTTP POST、GET messages、savedGame 首讀 | A 拒絕、仍須保存 B 的 timeout 勝；與排程可能競合 |
| 同前提未到期的 B 發訊 | HTTP POST，快照／savedGame／members | 成功保存訊息及 B timeout 勝；不續期 |
| 到期 A 重播原發訊、同步、讀清單 | POST 原請求／POST sync／GET messages | 舊收據可讀，快照 messages=[]、canAct=false，GET 拒，保存裁定且不續期 |
| 同房競爭發訊、重送、保存後重啟 | HTTP POST/GET、F4 原頁重整 | 次序嚴格遞增、原序號重播、盤不受影響、持久化 |
| 既有兩模式、配色及同步 SLA | F1/F2；真雙頁共用單調時間 | 兩入口可輪替、指定色字體；收到落子成功到對手顯示 ≤2 秒 |
