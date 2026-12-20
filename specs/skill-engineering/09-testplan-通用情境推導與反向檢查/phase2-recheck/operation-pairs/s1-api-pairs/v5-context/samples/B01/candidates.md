# 四子棋測試候選情境

規格位置以專案根為基準。依 [需求](project/specs/001-connect-four-online/spec.md)、[系統介面](project/specs/001-connect-four-online/plan.md#系統介面盤點)、[HTTP 合約](project/specs/001-connect-four-online/contracts/openapi.yaml)、[資料模型](project/specs/001-connect-four-online/data/data-model.dbml)、[技術研究](project/specs/001-connect-four-online/research.md)、[技術堆疊](project/specs/001-connect-four-online/techstack.md)、[畫面規劃](project/specs/001-connect-four-online/ui/plan.md) 與 project 內 reference 宣告整理。以下保留合併前的候選。

## US1 建房到終局

| 情境 | 執行同一操作的候選 | 只讀觀測、其他寫入者與不同效果入口 |
| --- | --- | --- |
| 建房首次、回應遺失重送、同 ID 不同暱稱、同 ID 同時送出 | F1 建立房間、B1 建房 POST、Service.create、Store.registerRoom | Store.createRoom 能建房但不帶操作收據；Store.members 只讀席位；另一建房請求可先寫收據 |
| 加入空位、同操作重送、不同人同時爭最後一席、滿房、未知或關閉碼、開始或終局後加入 | F1 加入、B1 join POST、Service.join、Store.joinRoom | Store.addMember 可寫席位但無房碼驗證與收據；members 只讀；先加入或等候離開會改空席；房碼無法恢復原席 |
| 第一席準備、第二席開局、兩席併發、同請求重送、不同 ID 重複準備、房外準備、抽籤首手兩值 | F1 準備、B1 ready POST、Service.ready、Store.ready | Store.createGame 直接開局、未經同等授權；members/savedGame 只讀；另一 ready 或等待離房可改狀態 |
| 已準備等候房有人離開、餘席準備清除、新人補位、末席離開、原離房重送 | F1/F3 離房操作、B3 leave POST、Service.leave、Store.leave | members 只讀但不直接列房碼有效性；後續 join 本身會寫席位，須先讀準備與席位；sync 可報到，只在時間條件固定時用於快照 |
| 合法重力與換手、錯誤玩家、錯誤手數、舊 gameId、欄 0/1/7/8、滿欄、開局前、終局後、房外輸入 | F2 點欄、B2 moves POST、Service.play、Store.play | Domain.play 只驗規則；Store.addMove 可另寫棋步但缺授權、狀態評估與收據；moves/savedGame 只讀；另一玩家、重送與逾時可能改寫 |
| 同一手同時提交、同次重送取原收據、同 ID 改欄、不同 ID 搶同手 | B2 moves POST、Service.play、Store.play；F2 控制停用另外驗 | 唯讀 moves/savedGame 區分重覆與回應一致；最後快照可能由另一請求建立成功，收據、操作識別與落子總數必須一併比對 |
| 直、橫、兩斜向、滿盤和局、滿盤末手連四、終局只能確認一次 | F2、B2 moves POST、Service.play、Store.play；Domain.play 可獨立算出同種結果 | Domain.resign/finish、Store.leave/assessRooms/sync 可能以不同理由終局；moves、savedGame 只讀；空盤、手數、結果不可只看勝方 |
| 舊版本晚到、其他房較新快照、2 秒同步、同機與人機、配色字體 | F1/F2 畫面；F2 房間狀態接收邊界依 UI/研究規劃 | 真 HTTP 同步正常路徑、受控交付順序的畫面案例；先交新版本再交舊版本；顯示正確無法證明儲存正確 |

## US2 期限、裁定與恢復

每一列都從合法席位、已下一手的未裁定對局開始，除非另列前提。A/B 分別為到期目標與對手，出手者身分另按輪次安排。宣告只證明入口存在，等價須確認授權、房間交易及提交。

| 情境與既有條件 | 執行候選 | 首讀與可能掩蓋錯誤的其他寫入者 |
| --- | --- | --- |
| 5 秒前仍可行棋、恰達 5 秒暫離；在線且當前玩家落子遭拒 | F2/F3、B3 sync、B2 moves 各依角色；Service.sync/play、Store.sync/play；無玩家命令可獨立用排程入口與 Store.assessRooms | members/moves/savedGame 唯讀時間、盤、結果；同步可重新確認在線並恢復；Domain.away/evaluate 可算門檻但無持久化 |
| A 在 29.999999 秒、B 在線：A 同步返回；重整、HTTP 重啟仍保持相同席位、盤、手數與輪替 | F3 原頁重整、B3 sync、Service.sync、Store.sync；Domain.checkIn 僅計算 | members/savedGame 可先讀；定時評估可暫停但不可代替 A 確認在線；B sync 只能確認 B；房碼加房效果不同 |
| A 恰達／超過 30 秒，B 在線，A sync 只讀裁定且不得續期 | F3 自動返回、B3 sync、Service.sync、Store.sync；Domain.checkIn 只算決策 | members/savedGame 首讀；排程與 B sync 可先寫 timeout；其他受期限規則約束的 moves、leave、messages 亦可先寫 |
| A 到期、B 尚可重連但已暫離：A sync 回等待，B 回來才獲勝 | F3/B3 sync、Service.sync、Store.sync；Domain.checkIn | 到期者 sync 不能更新 A；Store.assessRooms 可先寫 paused、但不能替代 B 返回；若 B 在這之前又到期，排程及其他受期限請求能先寫 void |
| 兩人到期且尚未裁定，先同步者也過期 | F3/B3 sync、Service.sync、Store.sync；定時單獨入口 Store.assessRooms | members/savedGame；任何可評估的請求或排程可先寫 void；終局後反覆同步不能改裁定 |
| A 到期、B 在線：A 是輪到者，合法落子遭拒且先保存 timeout；B 若是輪到者，合法落子亦不得搶先 | B2 moves、Service.play、Store.play；F2 只在具備送出前提時可觸發 | members/moves/savedGame；排程、任一席 sync、其他受期限命令都能先裁定；Domain.play、Store.addMove 缺效果與授權 |
| A 到期、B 尚未到期但暫離：A 或 B 是當前玩家，合法落子只能維持等待；兩席均到期則應先作廢 | B2 moves、Service.play、Store.play | members/moves/savedGame；B sync 能改成勝方、第二席到期能改成作廢；當前玩家資格和到期身分要各自固定 |
| 期限內且對局進行或暫停時合法認輸；離房重送、輸棋後再離房 | F3/B3 leave、Service.leave、Store.leave；Domain.resign 僅領域結果 | savedGame/members 首讀；重送只回原收據；另一玩家落子、離開、同步或排程可先終局 |
| A 到期、B 在線：A 離房拒絕；B 離房時已應先裁定 timeout，再依法離房且維持既有終局 | B3 leave、Service.leave、Store.leave；F3 同原憑證可達路徑 | members/savedGame；排程、同步及其他受影響命令能補做 timeout；Domain.resign 會給另一種結果，不能取代 |
| A 到期、B 尚未到期但暫離：A 離房拒絕並保留等待；B 是合資格席、離房屬暫停中的認輸；兩人到期則作廢並拒絕 | B3 leave、Service.leave、Store.leave | members/savedGame；其他席位同步在可返回時會改判；已確定的終局保持；等待與認輸需各自觀測 |
| 定時處理在無玩家請求下達 5 秒、A 到期 B 在線、A 到期 B 暫離、兩人到期、重複評估；評估交易失敗再執行 | 排程接線 → rooms.assessRooms → Store.assessRooms；Domain.evaluate 只算分支 | members/savedGame 唯讀；所有受期限的 HTTP 操作皆可能代做，獨立 Store 呼叫可保證不啟動排程；公開資料讀取未揭露房間保存狀態，也未提供可靠故障注入點 |

## US3 聊天與交互影響

| 情境 | 執行候選 | 只讀與干擾 |
| --- | --- | --- |
| 等候、進行、終局合法發送；兩發訊者排序、重整、跨服務恢復 | F4、B4 POST messages；沒有可確認等價的 Service/Store 公開寫入口 | B4 GET messages 只讀且不續期；B3 sync 亦回訊息但會評估及續期；另一訊息寫入可改排序；savedGame/moves 唯讀棋局 |
| 房外讀（GET、sync 的訊息欄及畫面）及寫（POST）、空白、99/100/101 碼位含補充平面字元、標記文字原樣 | F4、B4 GET/POST、B3 sync 取快照 | GET 可先讀已存在清單；訊息 POST 不可作為驗證原排序的第一次讀取；F4 顯示原字串與元素無標記語意可辨 UI 缺陷 |
| 同訊息重送、同 ID 變更文字、兩席同時發訊 | F4 重送、B4 POST | GET 讀完整排序、收據驗首次操作；其他發訊可填補位置，需指定發訊者與原文 |
| A 暫離未逾期，A 或 B 發訊不能回線；A 到期 B 在線，A 發訊拒絕、B 發訊適用已裁定結果且終局聊天室仍可使用 | B4 POST、F4 操作（僅畫面允許時） | GET/messages 先看訊息，members/savedGame 跨第一讀即觀察；排程、sync、moves、leave 可先裁定，GET 不判定期限 |
| A 到期 B 暫離，A 發訊拒絕並保持等待，B 可合法發訊且不復線；兩席到期，應保存作廢並拒絕兩者 | B4 POST；無已證實的等價公開低層入口 | GET、members/savedGame；B sync 在期限內可使 B 獲勝；排程與其他受影響命令可先裁定或推進至作廢 |
| 操作收據、棋步、訊息或裁定交易部分失敗 | 各原命令入口；定時另有 Store.assessRooms | 讀回公開狀態與收據；沒有可確認的提交故障注入與可控交錯，不從正常重送推論部分提交可重現 |
