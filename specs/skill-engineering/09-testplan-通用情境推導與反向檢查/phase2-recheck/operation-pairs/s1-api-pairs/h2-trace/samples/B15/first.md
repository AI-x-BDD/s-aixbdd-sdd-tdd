# P2-7 首次核對

**未通過。** 本次核對完整的 [修訂稿](after.md)，並與 [修前稿](before.md) 比對。12 個介面均有測試組，83 案包含每個故事各 1 個 Acceptance Journey，FR／NFR／SC 與各故事驗收情境均有列名或引用。以下為仍未通過的項目。此次為規劃核對，未執行應用測試。

## 本次修訂

- **BE-34 兩列仍無法檢出落子略過期限評估（Rules 3、4、6）。** 修前 T+29 時兩人均未到期。修後首列在 T+30，小明剛到期、小華離線 10 秒。新增列在 T+31，小明已到期 1 秒、小華離線 19 秒。兩列同由輪到的小華持原有效憑證送合法第 2 手，預期皆為 409 GAME_PAUSED、原一手、無勝方與原在線時間。T+20／T+12 的前置同步已可因小明暫離使房間處於 paused，排程也可在目標請求前後評估。錯誤實作只憑既有 paused 拒絕、完全略過本次到期評估，兩列仍得到相同 409、in_progress、空勝方、同一棋步與時間。現有首讀可抓到誤落子、誤判終局或誤續期，無法區分「落子命令完成評估」與「沿用既有暫停」。DB-08 只測 T+4 的成功落子，BE-26 只測 5 秒暫停後拒絕，DB-07 由評估者主動寫入，均不能抵用任一列。[案例](after.md#be-34-落子仍可續局的暫離者遇到期對手) · [合約 info.description 與 playMove](project/specs/001-connect-four-online/contracts/openapi.yaml)
- **兩列的公開候選缺少逐情境判定（Rules 3、4）。** HTTP 保留 Bearer、路由與錯誤映射，online context 存在排程干擾。服務層 `OnlineRoomService.play` 可保留原授權字串與參數，但資料未證實可獨立啟動且使用受控時鐘與相同提交路徑。Store `play` 可在停止 HTTP 應用後用同房、同席雜湊、合法第 2 手與明確 Instant 判定；能隔離排程並用 SELECT 首讀檢出棋步、勝方及在線時間的差異。但兩列即使在隔離環境仍可能沿用既存 paused，且沒有獨立唯讀房間狀態或評估歸因訊號。領域 `play/evaluate` 可在記憶體比較時點，缺少原憑證與交易保存。`sync/checkIn` 可續期並改判；`leave/resign/finish` 可另行終局；`assessRooms` 是獨立寫入者，均不能替代落子。`savedGame/moves/members` 只讀取各自欄位。保留 HTTP 保護，逐列限縮證據主張；目前欠缺能區分該次操作漏評估的公開觀測。[研究 §3–4](project/specs/001-connect-four-online/research.md) · [Store 宣告與讀取摘錄](project/reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt)
- **同類歸因缺口仍在（Rules 3、4）。** BE-30／32／33、35／37／38、40／42／43、60／62／63 的即時首讀都可能看到排程先行提交的 timeout／void。命令略過裁定仍能得到同一回應與保存值；例如 BE-33 可只因排程已結案而回 GAME_FINISHED。現稿列了共通風險，尚未分別比較保留各角色與時序的 Store play、leave、sync；聊天未見等價公開寫入宣告，排程與同步都不能替代。BE-31／36／41／61／64 的 in_progress 也不足以證明該操作完成等待狀態判定；DB-07 等待組讀到的 in_progress 與完全未寫相同。[期限案例](after.md#be-30-落子到期者遇在線對手) · [排程參考](project/reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java)

## 整份規劃的其他核對問題

- **Rules 1、3。** Seams 把 D4 的 HTTP 讀寫當作間接保存觀測，來源確實缺少 D4 公開 Store 寫入宣告，這項限制已列明。另一處 BE-50 觀測依賴 D2／D3 的 Store 讀取，但介面欄只列 B4、D4；TDD 的介面索引會漏掉實際斷言的保存與在線邊界。[BE-50](after.md#be-50-發訊息不改動同房棋局)
- **Rules 2、7、8。** BE-23／24 的收據、有效席與離房均可從公開通道規劃；時間 Fixture 則有先後矛盾。環境要求每次建立一手局於 T 先呼叫同步，DB-04 之後的「存取一手」被 DB-05 使用，但 Store sync 首次驗證是 DB-05 自己。應明示 DB-05 以已建立的 T 席位時間起步，或另具備當前案例已驗證的公開安排。另，BE-30～32 的前置敘述先安排 T+20／26 的同步才補述黃席第 1 手；該手需明定在 T 在線時完成，否則於同步時刻先遭暫停，後續測不到合法輪次的到期分支。[Fixtures 與時間](after.md#測試資料與環境) · [DB-05](after.md#db-05-首次離線門檻由公開同步依原時鐘判定)
- **Rules 4、5、6。** BE-43／44 首讀已取得兩席時間，卻僅限定小明仍為 T。若小華以合法原憑證同步、得到正確 timeout 與勝方但最後在線仍分別為 T+26／T+20，案例仍通過；依 FR-010 及研究 §3 對未到期來訪者的續期要求，首讀應能區分兩案的小華時間是否成為 T+30。BE-45 只覆蓋不同時點及先有到期者同步的前提。[BE-43 至 BE-45](after.md#be-43-同步仍在線者遇到期對手) · [研究 §3](project/specs/001-connect-four-online/research.md#3-持久化競態與重啟)
- **Rules 4、6、7。** FE-07 步驟 1 對三組都隔離小明、允許小華同步並要求小華先看到等待；第 3 組又要雙方最後在線同為 T。規劃沒有安排可同時滿足這兩個前提的公開操作。若小華靠 T+5 同步看到等待，她的到期點已變為 T+35，雙方在 T+30 返回得不到預計的雙到期作廢。若兩方自 T 起都隔離，則不能藉由該次同步取得步驟 1 聲稱的可見等待。[FE-07](after.md#fe-07-先下一手再隔離原頁並依期限處理)
- **Rules 4、6。** US1-2 的房滿與失效房碼只有 HTTP 拒絕案例。若後端正確回 ROOM_FULL／ROOM_NOT_FOUND，但 UI 無提示或把兩者顯示成同一原因，BE-03／04／24 仍可通過，FE-01 只走成功路徑。SC-004 也尚未在同一可達前提斷言重連後房間、原座、棋步、手數與訊息全部保存：FE-07 有受控重連但無既有訊息，FE-09 有訊息與重整但未明定最後在線時間及暫離前提。僅在實際暫離續局時丟訊息的錯誤可漏過兩者。[規格](project/specs/001-connect-four-online/spec.md) · [UI 錯誤回饋](project/specs/001-connect-four-online/ui/plan.md#5-驗證與錯誤回饋)

**語意閘門：** BE-34 兩列均可依 FR-009、FR-010 與現有合約判定等待、拒絕落子、不續期。查得的主要缺口為可達前提、覆蓋和公開取證，未確認有需要產品權責者決定且阻礙必要斷言的新語意閘門。
