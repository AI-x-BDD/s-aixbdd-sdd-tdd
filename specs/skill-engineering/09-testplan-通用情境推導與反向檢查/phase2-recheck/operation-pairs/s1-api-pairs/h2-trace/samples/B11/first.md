# P2-7 首次核對

結論：`after.md` 未通過。依 `before.md` 比對，本次反查只改動 BE-24，但仍有可通過現有斷言的錯誤。以下是文件核對，沒有測試執行結果。FR-009、FR-010 與 OpenAPI 全域規則及落子、同步、離房、發訊說明足以判定本次受影響的業務結果。未發現阻礙必要斷言的上游未決項目，無 `gate.md`。

## 反查修訂與時序

1. **BE-24 原到期前情境被移除（Rule 4、6、7）。** [修前](before.md#be-24-尚未到期的離線當前玩家落子)在 T+29 秒落子，兩席未確認時間為 29／28 秒。[修後](after.md#be-24-尚未到期的離線當前玩家落子)第一列改成 30／29 秒，小明已到期。第二列為 28／16 秒，小華在 T+12 秒的必要同步已看見小明暫離，故可在落子前先完成暫停。兩列雖都應拒絕並保留原棋步及時間，前提不同。具體漏網錯誤是 B2 只在兩席均暫離、房間仍為 playing、先到期者進入到期前最後一秒時錯誤接受合法輪次的落子。修前 T+29 若由落子先處理，會見到 200、多出第 2 手；修後第一列已有人到期，第二列較早且可已暫停，兩列仍能通過。BE-31 的操作者已先同步為在線，BE-36 是兩席在線，BE-30 的發起者已過期，DB-06 是本人同步，皆不能抵用。依據為 [FR-009、FR-010、Edge Cases](project/specs/001-connect-four-online/spec.md) 與 [playMove、syncRoom](project/specs/001-connect-four-online/contracts/openapi.yaml)。
2. **BE-24 的拒絕與等待保存仍不可區分（Rule 3、4、6）。** 於第一列固定小華原憑證、第 2 手及空欄，在小明剛到期、小華仍可返回但暫離、且先前尚未保存暫停時，請求必須在回應前完成等待狀態。B2 可以只回 409/GAME_PAUSED，未把房間從 playing 保存為 paused，照樣留下 in_progress、空勝方、原棋步及原在線時間，通過全部斷言。第二列的前置同步可先寫 paused；BE-31、FE-07 的同步也可先寫或補寫；BE-47 的 paused 是發訊結果。公開 `savedGame`、`moves`、`members` 的 SELECT 不讀房間狀態。現有首讀可證明棋步、結果和時間，缺少此情境在其他寫入前的可辨識暫停證據。依據為 [OpenAPI info.description、playMove](project/specs/001-connect-four-online/contracts/openapi.yaml)、[資料模型 room_status](project/specs/001-connect-four-online/data/data-model.dbml) 與 [research §3](project/specs/001-connect-four-online/research.md)。
3. **逾時結果的寫入者和回應前提交時點仍可被掩蓋（Rule 3、4、6、7）。** BE-21～23、25～27、44～46 的 HTTP 路徑能檢查路由、Bearer、回應與最終保存，但真 HTTP 的 online 環境存在定時評估，凍結時間和排除輪詢不足以控制它。例：BE-23 正常回 403/RECONNECT_EXPIRED，落子沒有保存 void，排程於回應前或回應後首讀前補存；首讀仍為 void，棋步和時間也相同。BE-28、29、30、47、48 同樣須區分先前的暫停、截止時的等待和各請求自己的效果。BE-34 的前置假定已保存 void，只測既成終局的重啟與返回。
   - B2/B3/B4 的 HTTP 落子、離房、發訊是各自的目標操作。原角色及資格不變時可比較各自對同一房間應做的裁定，其他命令有不同副作用，不能代驗該請求。同步與定時評估可改寫裁定，同步另可續期。GET messages 只讀訊息，Store 三個 SELECT 只讀各自結果。
   - 公開 `OnlineRoomStore.play`、`leave` 帶原成員摘要和明示時間，在不啟動應用的獨立環境可隔離排程，具比較價值。規劃未逐情境落成命令及首次觀測，也未證明等價授權與提交；DB-04 是在線正常落子，DB-05/06 是同步。服務 `play`、`leave` 接原 Bearer，但參考未證實可在保留接線與交易時獨立運行。`OnlineRoom.evaluate`、`play`、`resign` 只提供領域效果，無憑證驗證與提交證據。現有資料未證實公開的等價發訊執行入口。瀏覽器旅程仍各自驗證可見結果。這些比較與無法歸因的範圍未逐案寫入規劃，Seams 的概括敘述不能證明已覆蓋。依據為 [plan B3](project/specs/001-connect-four-online/plan.md)、[research §2–4](project/specs/001-connect-four-online/research.md) 與提供的 Store、Service、Scheduler、測試環境宣告。
4. **部分命令副作用未能以目前首讀判定（Rule 4、6）。** BE-26 若保存正確 timeout 並回 200、room=null，但漏釋離房者席位，仍通過其斷言；該案已有 members 通道，但未要求離房席消失。BE-46 若回 403、不帶訊息，正確保存 void 卻仍提交第 3 筆訊息，也會通過：兩席到期組沒有已證實可讀該清單的觀測身分，現有唯讀 Store 也沒有訊息查詢。BE-44、48 能由另一具資格原席讀，前提與 BE-46 不同。依據為 [leaveRoom、sendMessage、listMessages](project/specs/001-connect-four-online/contracts/openapi.yaml) 與 [資料模型 D1、D4](project/specs/001-connect-four-online/data/data-model.dbml)。

## 其餘清單項目

- **Rule 1、3、8。** 12 個介面編號、名稱、類型、單一分組及命令來源相符。D4 僅有 HTTP 讀寫，參考未提供公開的直接訊息存取方法。BE-24 的第二次目標落子埋在「前置條件」，「輸入」只寫 T+30；依欄位執行時無法從同一處得到兩組完整操作時點。
- **Rule 2、7。** 三個故事順序及各故事案例類型順序相符。BE-14 的「七手紅方勝局」在 BE-07 後即標為可用，但 fixture 依賴 BE-16 才驗證的連四終局。若終局尚未實作，BE-14 可能因仍在進行而驗不到其前提。DB-03「必須不變」的房與成員身分未明列準備前的公開讀取；DB-05 宣稱棋步不變，但觀測欄只列房間狀態與 members，漏存或改動首手無法用所列通道判定。
- **Rule 4、5。** 每個故事恰有一條 Journey，棋步重算確認 BE-16 四方向首次連四均在所列終手、BE-17 滿盤無連四、BE-18 第 42 手首次連四；BE-38/39 的資料分別為 100／101 個碼位。BE-43 把發訊、唯讀 GET 各自不得續期的兩個命令放進一個 Slice，兩者可獨立失敗。FE-12 把 UI §5 的空白、超長提示示例硬定為字串，其中空白提示有 UI 依據；草稿一般維持原值沒有同等明文，符合相應錯誤提示且清除草稿的實作可能被誤判。BE-22 的「接受落子或讀不到逾時勝」及 BE-44～48 的「結果與上述不同」未指明可區分的實際回應或首讀值。
- **Rule 6。** 需求表列齊 FR／NFR／SC 及故事內驗收情境，FE-06 有可判定的 2 秒門檻。部分映射超出實際斷言：BE-05 引用 FR-016 卻未在涵蓋表漏列該案例的同一需求（表中有 BE-05）；實際不一致例為 BE-32 引用 FR-015 而在該列有列，BE-38 引用 SC-005 且在該列有列，但本案只讀兩名成員，房外 0 則由 BE-40／FE-10 觀測。FE-10 引用 US3-2 只斷言房外讀取，房外寫入與不合規內容各由 BE-39、BE-41、FE-12 觀測。US2-4 的孤立等待在 BE-24 等案尚未證明由各請求完成，不能只按表格計為已涵蓋。
