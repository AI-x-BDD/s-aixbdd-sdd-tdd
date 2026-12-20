# Phase 2 步驟 5｜選案

沿用 [candidates.md](candidates.md) 全部 C01–C60。依 [spec](project/specs/001-connect-four-online/spec.md)、[合約](project/specs/001-connect-four-online/contracts/openapi.yaml)、[介面盤點](project/specs/001-connect-four-online/plan.md)、[資料模型](project/specs/001-connect-four-online/data/data-model.dbml)、[UI](project/specs/001-connect-four-online/ui/plan.md) 與 [研究](project/specs/001-connect-four-online/research.md) 選案。合約明定對局中相關命令須於回應前保存期限裁定，即使命令被拒。同步才可續期。離線但未到期的原席仍可離開、聊天，前提符合各命令合約。下列案例編號指向本步將寫入的 draft.md。

| 候選與去向 | 前提、操作與預期 | 選用入口及依據 |
| --- | --- | --- |
| C01 → D01、B01–02、J01 | 小明建房，小華按回傳房碼加入；共用同房且席位不同。 | D1 Store registerRoom/joinRoom 及 members，B1、F1；FR-001。 |
| C02/C04 → B03/D02 | 雙席已滿拒第三人；僅一空位時小華與小美競爭，只一席提交。 | B1 join 查錯誤，D1 joinRoom 查提交；FR-002/016。 |
| C03/C12/C13 → B04、D05–06、B10–11 | 未知碼拒絕；剩餘已準備席在另一席離開後清準備，新人可補；最後一席離開後重送原收據、原碼失效。關房碼拒絕合入 B11。 | D1 leave/members、B1 join、B3 leave、F1/F3；FR-002/007/016。 |
| C05/C06 → B05–06 | 首次建房或加入回應未交付，原請求取回原席與原收據；原憑證和 ID 更換動作、目標、輸入時拒絕。 | B1～B4 有收據的命令；FR-016、合約全域規則、DBML 收據。 |
| C07/C08 → F01–02、B07、B31 | 兩空格暱稱及空房碼顯示各自欄位提示；房外或缺憑證走各受保護路徑，拒絕且無資料外洩。聊天授權合入 B31。 | F1、B1 ready、B2 moves、B3 sync/leave、B4 GET/POST；UI §5、FR-016、合約。 |
| C09/C10/C11 → D03–04、B08–09、J01 | 單席準備保持等候；雙席準備得到同局空盤並覆蓋兩種首手。相同 ID、改 ID 重按及同時準備均指向唯一棋局。 | D1/D2 ready、members/savedGame，B1 ready、F1/F2；FR-003/016。createGame 另寫棋局，不當作 ready。 |
| C14–C21 → D07–10、B12–18 | 第 1、7 欄重力與換手；隔離錯席、錯局與手數、滿欄、越界、未開局與終局；同 ID 重送只一手，不同 ID 同手競爭只一手。 | B2、D2 play 及 moves/savedGame；FR-004/005/016、SC-003、合約。addMove 無對局操作授權，不代替 play。 |
| C22/C23/C24/C25 → D11、B19a–c、J01、D19/B24 | 勝負競合保留首個已確認終局；四方向、42 手無連四和局與第 42 手連四；已終局後 leave/sync/評估不覆蓋。 | D2 play/leave 及 savedGame、B2/B3、F2；FR-006/008/016。競合重疊與兩種已知先後的主張各自限定。 |
| C26–C29 → J01、F03–07、N01 | 兩頁同局同回合；同房 9 後舊 8 與異房較高版不套用；三局各六手量成功確認到對手畫面；同機、人機和線上視覺各保留。 | F1/F2、B2/B3；FR-004/017/018、NFR-001、SC-002、UI §2–5。晚到案例用瀏覽器，Node 狀態入口待證。 |
| C30/C31/C32/C33/C34 → D12–13、B20–23、J02 | 4.999 秒可下、5 秒起等候；29.999 秒原席同步且僅本人續期；重整或服務重啟恢復；房外持碼不能接管；具資格席於正常或暫停中離開判認輸。 | D2/D3 sync/play/leave 及 members/savedGame、B1/B2/B3、F3；FR-008–011/015/016。 |
| C35–C38 → D14–17、B25、J02 | 30 秒按對手在線、離線未到期與到期三態；分原逾期席、合格對手同步，等待後合格方返回與雙方到期分別裁定。逾期返回只讀且不續期。 | D3 sync/members、D2 savedGame、B3、F3；FR-010、合約 sync。 |
| C39 → D18、B26 | 單獨評估達 5/30 秒；可直接查逾時勝、作廢和時間，5 秒暫停保存缺獨立公開首讀，保留畫面及可行棋觀察。 | D3 assessRooms/members、D2 savedGame、B3 定時接線；plan B3、FR-009/010。 |
| C40 → R1 | 部分交易失敗後按原在線時間再評估。公開 Connections 能提供連線；缺在房交易部分寫入後、提交前可重現的故障證據，回滾及重試待覆蓋。 | Store assessRooms/sync、B3 皆為候選；plan B3、DBML 房交易。 |
| C41/C42/C43/C44 → D20–23、B27a–d | 合法手在 30 秒觸發；區分小明或小華當前席、對手在線或離線未到期，以及雙到期。均無落子，保存逾時、等待或作廢；可讀兩人的期限維持。 | D2/D3 Store play + savedGame/moves/members，保留 B2 傳輸／授權；FR-005/009/010、合約。Domain 僅判定，sync/leave/chat/評估可另寫。 |
| C45/C46/C47/C48 → D24–27、B28a–d | 原席在期限時離開；按發起者資格及對手狀態分開檢查先保存逾時勝、等待、仍可認輸和作廢。 | D2/D3 Store leave + savedGame/members，保留 B3；FR-008/010/016、合約。Domain 不驗提交，sync/play/chat/評估可另寫。 |
| C49/C50/C51/C52 → B40–44 | 原兩席送合法文字，按逾期、在線或未到期離線資格分案；等待仍可聊天；在逾時裁定中檢查拒絕或提交、盤面和期限。雙到期的訊息筆數缺有權首讀。 | B4 POST、GET messages、D2/D3 savedGame/members；FR-010/012/013/016。未有聊天 Store/Service 宣告；須保留排程歸因限制。 |
| C53 → D07、D24–27、B45–48 | 未到期合法落子、離開、送訊與讀訊均不續期；有時鐘控制且有唯讀值的席位分路徑取證。離開席從 members 消失，其舊時戳列未涵蓋。 | D2/D3 Store、B2/B3/B4、members；FR-010、合約。 |
| C54–C60 → B31–39、J03、F08–10 | 三個獨立身分驗證讀寫、排序與重整；空白及超長拒絕，1/99/100 碼位保留；純文字；原 ID 競合只一筆、不同席序號遞增；重啟讀回完成局及訊息。 | B4 POST/GET、B3 sync、F3/F4；FR-012–016、SC-004/005。重啟用同資料庫；沒有可獨立呼叫的聊天 Store。 |
