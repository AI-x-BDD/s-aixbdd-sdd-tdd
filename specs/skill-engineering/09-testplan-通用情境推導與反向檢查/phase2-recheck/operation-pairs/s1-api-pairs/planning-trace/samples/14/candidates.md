# 四子棋測試情境候選

以下來源路徑相對於專案。S = specs/001-connect-four-online/spec.md，P = 同目錄 plan.md，A = contracts/openapi.yaml，D = data/data-model.dbml，U = ui/plan.md，R = research.md。時間以兩席最後確認在線為準。

## 選案前語意核對

- S FR-005 與 A playMove 將拒絕落子與獨立逾期裁定分開：落子不得改盤或手數，30 秒的應有裁定仍須在受影響操作回應前完成並保存。不可一律斷言結果不變。P B3 另明定定時交易失敗回滾及重評。
- S FR-009～011、A syncRoom/leaveRoom/sendMessage 與 D D3：5 秒暫離、30 秒到期均包含等號。先認定續期資格，只有合格原玩家同步才更新其時間。已過期者同步可讀，不續期。仍有資格但暫離的對手須等待，該席同步返回時可獲勝，兩席到期作廢。仍具資格的成員可於暫停中離開並認輸，已有裁定的離開不改判。
- S FR-016、A info/Receipt、D online_operation_receipts：相同身分與同一請求回原收據，房間快照以當前狀態為準。不同請求同鍵衝突。原收據可讀的規則不授權二次生效。S FR-013 依 Unicode 碼位計數，文字原樣保存。
- 同一合法角色、同一前提、同一事件與觀測時點下，上述必要效果可判定。拒絕細節若合約允許多種值，只斷言必須共有的效果。HTTP 排程隔離與資料存取寫入入口是控制能力問題。

## 候選清單（合併前）

| 情境及來源 | 可達前提與輸入 | 預期與首觀測 | 公開候選與用途 |
| --- | --- | --- | --- |
| 建房、重送、回應遺失、跨房同鍵（FR-001/016，A、D1） | 小明建房，同鍵原內容重送或改名；兩目標同鍵競爭 | 原房及收據；改名衝突；跨房只一提交 | F1、B1 create/join、Service create/join、Store registerRoom/joinRoom；members 驗席位 |
| 入房界線（FR-002/011，A、D1） | 空房碼、不存在、關房、最後空位、已滿、已開局；兩不同訪客競爭末席及同人原請求重送 | 按條件拒絕，只有末席獲一人；原席位不得接管 | F1、B1 join、Service join、Store joinRoom；addMember 僅底層約束 |
| 準備競態（FR-003/016，A、D1/D2） | 一席準備、第二席準備、雙席重疊、同鍵重送、房外準備 | 等候或唯一新局；先手合法且同盤；房外拒絕 | F1、B1 ready、Service ready、Store ready；createGame 只守每房唯一 |
| 等候離房（FR-007/016，A、D1） | 已準備的一方留房，另一方離開；補位；末席離開；離房重送 | 清除準備、座位可補；末席使房碼失效；原收據與空快照 | F1、B3 leave、Service leave、Store leave + members |
| 正常落子及過期快照（FR-004/005，A、U、D2） | 先手在 1 欄落子；下一回合先交較新快照再交舊快照；異房快照 | 最低空列、增加一手、換手；雙頁更新不回退 | F2、B2 moves、Service play、Store play、Domain play；B3 sync 會續期 |
| 拒絕落子（FR-005/016，A、D2） | 分別固定在線與其他合法條件，只變房外、輪次、手數、棋局識別、滿欄、0/8 欄、未開局、已終局 | 對應拒絕，持久盤、手數、結果保留 | F2、B2 moves、Service play、Store play + savedGame/moves、Domain play |
| 重送、交錯與終局（FR-006/016、SC-003，A、D2） | 同一手兩請求；不同鍵同一手；勝負成立後再送 | 原收據或一手成功；不能再提交或換手 | B2 moves、Service play、Store play + savedGame/moves；Domain 不含收據 |
| 四種連線及滿盤（FR-006，S、A、D2） | 直、橫、兩斜向、滿盤無連四、滿盤同時連四，各由實際欄序列建立 | 勝方或和局；末格連四優先；終局鎖盤 | Domain play、Store play、B2 moves、F2；savedGame 讀取 |
| 暫離與返回（FR-009～011，P B3、A、D3） | 4.999999、5、29.999999 秒；原頁重整、重啟；仍在線者正好輪到；房外用房碼 | 5 秒暫停、未到期原位續局、房碼無效；時間與盤面分別觀測 | F3、B3 sync/moves、Service sync/play、Store sync/play + members/savedGame；Domain evaluate/checkIn |
| 到期命令（FR-010/016，A info、D3） | 詳見下表每列，首讀前禁止其他寫入 | 拒絕也保存應有裁定，只同步能續期 | HTTP、Service、Store、Domain、定時與唯讀候選逐列展開 |
| 定時評估（FR-009/010/015，P B3、R §3） | 無玩家呼叫時達門檻；資料存取失敗後重評 | 評估寫入已提交裁定；失敗交易不改原狀 | Store assessRooms + savedGame/members；Scheduler 設定只有宣告；Domain evaluate 無提交 |
| 同機與人機、視覺（FR-017/018，U §2–4） | 模式入口、同機紅黃兩手、人機一手及電腦回合、線上雙色 | 各入口可玩、回合與棋色正確；CSS 與按鍵可用 | F1/F2 瀏覽器；後端棋局不能驗 UI |
| 聊天排序及原文（FR-012/014/015/016，A、D4、U） | 小明「你好」、小華「<b>將軍</b>」、同鍵重送、雙席重疊、同房重整與終局後讀 | 順序唯一、原文、原發訊者、棋局不變 | F4、B4 POST/GET、規劃 D4 公開持久化；GET 唯讀 |
| 聊天拒絕（FR-013、SC-005，A、D4、U） | 99/100/101 碼位、含補充平面字、0/空白、房外讀/寫、到期寫 | 合法上限、拒絕與無洩漏、持久訊息不新增 | F4、B4 POST/GET、規劃 D4 公開持久化 |
| 同步量測（NFR-001、SC-002，A、R §2/4） | 隔離雙前景本機頁面、無額外延遲，落子成功回應至對手新盤與新回合 | 間隔 ≤2 秒 | F2 + B2/B3 真服務；單元或資料庫無法量端到端 |

## 到期競合候選逐情境

除另註，固定一手已提交，A 在 t0 同步，B 在 t0+29s 前最後同步（保持 B 在線時取 +29s），t0+30s 後只有目標操作可寫。共同首讀候選是 Store.savedGame、moves、members；HTTP sync 可能補寫，GET messages 只可取證訊息。Service 宣告具 Authorization，但建構接線未證實；Store 公開方法可直接建構且作持久化候選，但須核對該方法的授權及交易效果；Domain 不提交；assessRooms 是獨立寫入者。

| 操作／角色 | 前提及輸入 | 必要效果 | 待比較的操作邊界 |
| --- | --- | --- | --- |
| 落子／過期 A | A 輪到且正確手數，B 在線，30 秒 | 拒絕，保存 timeout/B，不落子、不續期 | F2、B2 moves、Service.play、Store.play、Domain.play/evaluate |
| 落子／在線 B | B 輪到且本可勝，A 到期，30 秒 | 拒絕，不以連四取代 timeout/B | 同上 |
| 落子／未到期但暫離 B | B 輪到，B 最後確認 +10s | 等待，不落子、不續期、無勝方 | 同上 |
| 同步／過期 A | B 在線 | 成功讀 timeout/B，不更新 A | F3、B3 sync、Service.sync、Store.sync、Domain.checkIn |
| 同步／過期 A | B 最後確認 +10s；其後 B 在自己 30 秒前返回 | 先等待，不更新 A，B 返回時保存 timeout/B | 同上 |
| 同步／可返回 B | B 暫離但有資格，A 到期 | 此次返回使 B 獲勝；A 不續期 | 同上 |
| 同步／兩席皆到期 | 最後確認皆 t0 | 讀 void 無勝方，兩席都不續期 | 同上 |
| 離房／過期 A | B 在線 | 拒絕，保存 timeout/B，保留 A 會籍且不續期 | F3、B3 leave、Service.leave、Store.leave、Domain.resign/evaluate |
| 離房／在線 B | A 到期，B 尚有資格且在線 | 保存 timeout/B，再處理已裁定房的離開 | 同上 |
| 離房／仍具資格的暫離 B | A 到期，B 最後確認 +10s | B 認輸、A 獲勝，B 不因離開被算返回 | 同上 |
| 發訊／過期 A | B 在線 | 拒絕但保存 timeout/B，原訊息與時間不變 | F4、B4 POST messages、待設計具交易的 D4 寫入；無現成 Service/Store 聊天宣告 |
| 發訊／在線 B | A 到期 | 訊息可保存，獨立保存 timeout/B，不續期 | 同上 |
| 發訊／仍具資格的暫離 B | A 到期，B 最後確認 +10s | 有會籍可發訊，仍等待且不續期 | 同上 |
| 定時／一在線、一暫離有資格或雙方逾期 | 沒有同步或其他命令 | 提交 timeout、繼續等待或 void，且不改最後在線 | Store.assessRooms、定時接線；Domain.evaluate 只判定 |
