# Phase 2 步驟 5｜入選情境

目標 `project/specs/001-connect-four-online/spec.md`。C01–C78 沿用 [合併前候選](candidates.md)。A＝小明，B＝小華，C＝小美。B1–B4、F1–F4、D1–D4 沿用 [介面盤點](project/specs/001-connect-four-online/plan.md)。門檻以 [OpenAPI info](project/specs/001-connect-four-online/contracts/openapi.yaml) 及 FR-010 為準，受影響命令回應前須完成應有的裁定，即使拒絕；已裁定結果保留。下表的案例識別沿用至草稿。分開重建的參數列共用一項意圖。

| 候選 | 入選前提、操作及預期 | 入口／首讀與取捨 | 來源／去向 |
| --- | --- | --- | --- |
| C01 | 新 A 用「小明」建房，一房一席、取得房碼及識別 | B1；Store.registerRoom/members 用於資料案例；createRoom 只建前提 | FR-001/015，S01、J1 |
| C02 | 遺失建房成功回應，同鍵同請求重送，原 201 與原收據 | B1，members 核對席位 | FR-016，H01 |
| C03 | 同憑證同鍵向兩房加入，重疊提交，一勝一衝突且僅一房有新增 | Store.joinRoom 跨房；members 分別首讀；B1 保留衝突接線。異動作的鍵比對共用衝突契約，另留 HTTP 樣本 | FR-016、D1，S03、H02 |
| C04 | 空白暱稱建房／空房碼加入，對應提示且留在表單 | F1 分兩份資料；表單驗證以畫面為準 | FR-001、UI §5，F01 |
| C05 | B 以 A 房碼加入，房相同、座位相異 | B1＋F1；Store.joinRoom/members 作前提能力 | FR-001，S02、J1 |
| C06 | 等候雙席已滿，C 加入被拒，兩席不變 | B1＋F1，members 首讀 | FR-002，H03、F02 |
| C07 | 從未存在／關閉的房碼拒絕，提示無效 | B1＋F1，共用 ROOM_NOT_FOUND，關房本身由 S04 驗 | FR-002/007，H04、F02 |
| C08 | 兩名訪客競逐末一席，一人成功一人房滿 | Store.joinRoom、members；B1 授權及錯誤由 J1/H03 保留 | FR-002/016，S05 |
| C09 | 加入回應遺失後重送，原 201 與同席同收據 | B1、members | FR-016，H05 |
| C10 | 已入房 B 用新鍵再加入，拒絕且無新席 | B1、members | FR-016，H06 |
| C11 | 暫停或終局房，C 試取原座，拒絕且無替換 | B1、members；與房外同步分測 | FR-011，T01 |
| C12 | 等候房 A 已準備，B 離開，A 清準備且 C 僅補一席 | Store.leave / joinRoom / members；F1 顯示另驗 | FR-007，S06、F03 |
| C13 | 最後席位離開，舊房碼失效 | Store.leave 後 joinRoom、B3/B1 | FR-007，S04、H04 |
| C14 | 等候離開原鍵重送，原收據、空快照；舊身分同步拒絕 | B3 兩個獨立行為 | FR-007/016，H07、H08 |
| C15 | 雙席只有 A 準備，僅 A ready、尚未開局 | Store.ready、members/savedGame；B1/F1 由 J1 驗 | FR-003，S07、J1 |
| C16 | 第二席準備，兩種可控先手各開出一局空盤 | Store.ready；B1、B3、F1/F2 雙頁由 J1 驗 | FR-003，S07、H09、J1 |
| C17 | 兩席並發準備只開一局；首手後同鍵回放、新鍵準備不清盤 | Store.ready/moves/savedGame；分開開局及重入 | FR-003/016，S08、S11 |
| C18 | C 對既有房準備，拒絕且保留房況 | B1、members/savedGame | FR-016，H10 |
| C19 | 空欄與已有棋的欄落子，最低空格、手數遞增、交棒 | Store.play 及 B2；領域單獨可測重力，整合需要交易及快照 | FR-004/005，S09、H11 |
| C20 | 同手同鍵重疊／成功回應丟失後重送，一顆、換手一次、原收據 | Store.play/moves 競態，B2 重送原收據；落子交易中斷另案 | FR-016、SC-003，S10、H12 |
| C21 | 同手不同鍵、不同欄競爭，恰一成功 | Store.play/moves | FR-005/016，S12 |
| C22 | 非當前席提交合法欄與新手，WRONG_TURN | B2，savedGame | FR-005，H13 |
| C23 | 當前席送舊手／不同 gameId，STALE_TURN | B2，savedGame；領域入口無 gameId 交叉檢查 | FR-005，H14 |
| C24 | 第 3 欄第六顆成功；滿六顆的後續拒絕 | B2，savedGame；接受與拒絕分案 | FR-005，H15、H16 |
| C25 | 當前席送 0／8 欄，INVALID_COLUMN | B2，savedGame | FR-005，H17 |
| C26 | 已終局再送合法格式新操作，盤及結果不動 | B2，savedGame | FR-005/006/016，H18 |
| C27 | 房外有效 Bearer 嘗試走棋，拒絕且無房資料 | B2，savedGame | FR-016，H19 |
| C28 | 延遲命令回應且收到新舊同房版本，盤、手及回合保持新值 | F2 固定交付順序；同步本身另驗 | FR-004、UI §3–5，F04 |
| C29 | 切換房之後前房舊回應才抵達，保留新房 | F1/F2；與同房 revision 分案 | UI §3.4、FR-004，F05 |
| C30 | 前景本機雙頁，由成功確認到對手看到落點與新回合 ≤2 秒 | F2＋B2/B3 真服務，逐次門檻 | NFR-001、SC-002，N01 |
| C31 | 建房至七手直連四，兩頁同一勝方且鎖盤 | F1/F2＋B1–B3 真服務；Journey 保留完整路徑 | US1 Independent Test、SC-001，J1 |
| C32 | 橫向和兩種斜向各完成連四，保存勝方並鎖盤 | B2＋savedGame，OnlineRoom.play 可驗棋型而無保存 | FR-006，H20 |
| C33 | 第 42 手填滿且無連四，和局無勝方 | B2＋savedGame | FR-006，H21 |
| C34 | 第 42 手同時連四及滿盤，仍判連四 | B2＋savedGame | FR-006，H22 |
| C35 | 終局手與離開有兩個可證提交順序，保持先裁定、敗方指令不覆蓋 | Store.play/leave＋savedGame，定序各案；HTTP 各基礎行為保留，重疊次序受控制能力限制 | FR-006/008/016，R01 |
| C36 | 落子與收據交易中斷全部回滾；提交流失回應重送不重下 | Store.play＋savedGame/moves；回應流失合入 H12，指定交易故障為能力待證 | FR-015/016、D1/D2，S13、H12 |
| C37 | 同庫重啟讀終局，同盤、手數與勝方 | B3 sync、savedGame 首讀 | FR-011/015/016，T02 |
| C38 | playing 或 paused 且成員仍具資格，主動離開判認輸 | Store.leave＋savedGame；F3 提示另驗 | FR-008，R02、F07 |
| C39 | 已終局離開、重送及另一席離開，保留原終局 | B3＋savedGame，活躍席位首讀；離開回放基本合入 H07 | FR-008/016，T03、T04 |
| C40 | B 未同步 4.999 秒，輪到在線 A，可落子 | Store.play/moves，無背景寫入 | FR-009，R03 |
| C41 | B 未同步 5／5.001 秒，A 合法落子遇暫停 | Store.play 隔離；B2/F3 整合由 T05/J2 保留，sync/assessRooms 會改寫，不當首讀 | FR-009，R04、T05、J2 |
| C42 | 暫離未到期的原人落子／聊天／離開不算返回；各按資格處理 | Store.play、B4 POST、Store.leave 分案；members 首讀 | FR-008–010/012，R02、R05、M01 |
| C43 | 在線合法落子、發訊息均不更新最後在線 | Store.play、B4 POST，各於時間差非零時 members 首讀 | FR-010/012，R03、M01 |
| C44 | 純定時評估遇單房資料錯誤；回滾後下一次重評 | Store.assessRooms＋members/savedGame；故障定位為能力待證，重評不先 sync | B3、D2/D3、FR-010/015，R06 |
| C45 | B 的 29.999 秒原位同步，A 在線，有一手，恢復盤與回合 | Store.sync＋members；B3/F3 由 T06/J2 保留 | FR-009–011、SC-004，R07、T06、J2 |
| C46 | 兩席均 away 且未到期，先 A 再 B 同步，先續一席仍停，後恢復 | Store.sync＋members，兩次各有斷言 | FR-009/010，R08 |
| C47 | 同庫重啟，期限前和期限到達的原人同步 | B3＋members/savedGame，重啟保留證據；HTTP 觸發歸因見風險 | FR-010/011/015、SC-004，T06、T07 |
| C48 | A 正好到期、B 在線，A sync 可讀 timeout、B 勝、A 時間不動 | Store.sync 首讀 savedGame/members；HTTP T07 | FR-010，R09、T07 |
| C49 | A 到期、B away 但未到期，A sync 仍等待，時間不動 | Store.sync＋members/savedGame；用命令回傳觀測 paused | FR-010，R10 |
| C50 | A 已到期、B 可返回，B sync 使自己逾時勝、A 不續期 | Store.sync＋members/savedGame；F3 由 J2 | FR-010，R11、J2 |
| C51 | 兩席同點到期／等待到最後一席到期，void 保留 | Store.sync／assessRooms＋savedGame；曾等待與同到期分資料 | FR-010/016，R12、R23、J2 |
| C52 | 輪到到期 A，B 在線，A 送合法棋，被拒且先保存 B 逾時勝 | Store.play 排除其他 writer，savedGame/members/moves 首讀；B2 保留權限及錯誤 | FR-005/010、OpenAPI info/moves，R13、T08 |
| C53 | 輪到在線 B，A 到期，B 不能偷下一手且先保存 B 逾時勝 | 同 C52，但獨立角色前提、有先前一手 | FR-005/010、OpenAPI info/moves，R14、T09 |
| C54 | 到期 A 離開、B 在線，拒絕且保存 B 逾時勝，A 未釋位 | Store.leave 排除 writer，savedGame/members 首讀；B3 拒絕接線 | FR-008/010、OpenAPI info/leave，R15、T10 |
| C55 | 在線 B 主動離開、A 到期，先裁定 B 逾時勝，再終局離開 | Store.leave、savedGame/members；B3 保留 | FR-008/010、OpenAPI info/leave，R16、T11 |
| C56 | 到期 A POST 訊息，B 在線，拒絕、無新訊息且應已保存逾時勝 | B4；先 savedGame/members 後 B GET。缺聊天獨立寫入入口，保留整合且記歸因風險 | FR-010/012/016、OpenAPI info/messages，M02 |
| C57 | 在線 B POST 訊息，A 剛到期，先裁定 B 勝且接受終局聊天、B 不續期 | B4；先 savedGame/members 後 B GET，歸因同 M02 | FR-010/012，M03 |
| C58 | 兩席剛到期且未評估；落子／離開／發訊各拒絕且應保存 void | 三個獨立指令；Store.play/leave 隔離，聊天留 B4 可證部分；B2/B3 保留 | FR-010、OpenAPI info，R17、R18、T12、T13、M04 |
| C59 | A 過期而 B 待返，A 落子／離開／傳訊各拒絕，保留等待及資料 | Store.play/leave 隔離；B4 GET 只讀訊息；B3 sync 可讀等待也可改寫，只作補充 | FR-010、OpenAPI info，R19、R20、T14、T15、M05 |
| C60 | A 過期、B 待返，B 各自落子拒絕、傳訊可用、合格離開認輸；不續期 | Store.play/leave 隔離，B4 走 HTTP；各入口保留相同角色資格 | FR-008–010/012，R21、R22、T16、T17、M06 |
| C61 | 時鐘到 5 秒或 30 秒，定時評估單獨執行，區分暫停、逾時勝、等待、作廢 | Store.assessRooms 是目標，members/savedGame 首讀，後用不改寫的公開方式如果可用；等待/暫停缺純讀狀態入口 | plan B3、FR-009/010，R23 |
| C62 | 連四終局後到 30 秒再 sync／評估／操作，原終局不動 | Store.sync/assessRooms，B2/B3 常規終局操作已有 H18/T03 | FR-006/010/016，R24 |
| C63 | 失原憑證，以房碼或新 Bearer 無法接管或讀回 | 加入合入 T01；B3 sync 另案；F3 保留 | FR-011/016，T01、T18、J2 |
| C64 | 等候／對局／終局的原席發訊，文字、暱稱、序號正確，盤與回合不動 | B4 POST/GET；savedGame 首讀；J3 驗雙頁 | FR-012–015，M07、J3 |
| C65 | 1／99／100 碼位合法，包含第 100 碼位為補充平面字 | B4 POST/GET，原字串比對 | FR-013，M08 |
| C66 | 101 碼位／空白／空字串拒絕，列表順序不變 | B4、F4；空字串允許依 schema 拒絕，不鎖定錯誤碼 | FR-013，M09、F08 |
| C67 | 另一房成員與僅有房碼的新訪客對目標房 GET／POST，無洩漏、無新增 | B4、目標房原席 GET；F4 由 J3 | FR-013/016、SC-005，M10、M11、J3 |
| C68 | 兩席並發送不同文字，每則一次且兩席讀同升序 | B4 POST/GET | FR-012/016、D4，M12 |
| C69 | 同一訊息並發／丟回應重送，原收據與序號且只一筆 | B4 POST/GET | FR-016，M13 |
| C70 | 同憑證同鍵換文字，衝突且原訊息、序號不動 | B4 POST/GET | FR-016，M14 |
| C71 | 有權原席 GET，可讀既有清單且不續期、不改棋局 | B4 GET＋members/savedGame | FR-010/012/015，M15 |
| C72 | 兩人各發一則，第三頁驗隔離，原分頁重整；一致順序、暱稱與盤面 | F4、B4、B3 真服務 Journey | US3 Independent Test、FR-012/013/015、SC-004/005，J3 |
| C73 | 傳送標記字串，另一頁以文字節點顯示原文 | F4 DOM；B4 保留純文字 | FR-014，F09 |
| C74 | 同庫重啟讀回終局棋局與聊天，保留盤、結果、作者與順序 | B4 GET＋B3、savedGame；額外保留跨重啟場景 | FR-015、SC-004，M16 |
| C75 | 訊息與收據交易中斷，兩者共同回滾，同鍵重試只一筆 | B4＋GET；未見聊天 Store 或可定位的故障邊界，留條件式案例及風險 | FR-015/016、D1/D4，M17 |
| C76 | 同機雙人落兩手，紅黃輪替且重力 | F1 既有模式實際入口 | FR-017，F06a |
| C77 | 人機首手後，電腦下一手，思考期間停用輸入 | F1 既有模式實際入口 | FR-017，F06b |
| C78 | 開線上房與棋盤，指定配色、系統字體，鍵盤可操作 | F1/F2，線上視覺；不把線上色碼套成既有模式規格 | FR-018、UI §2，F06c |
