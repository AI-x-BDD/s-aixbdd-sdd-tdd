# P2-6／P2-7 首次查核結果

查核對象為 [input.md](input.md)。依 [Rule 1–8](project/.agents/skills/testplan/rules/測試計劃-格式規範.md)、目標 spec 的規格、介面盤點、研究、技術堆疊、OpenAPI、資料模型與 UI 規劃，以及專案提供的能力摘錄查核。技能附帶的結構檢查回傳 `findings: []`。

| 問題與原案 | 依據 | 具體錯誤與可觀測差異 |
| --- | --- | --- |
| BE-27、BE-28、BE-30–36、BE-38–39 的 HTTP 逾時保存無法歸因 | OpenAPI `info.description` 要求受影響操作在回應前完成並保存裁定。research §3–4、OnlinePresenceScheduler 與 OnlineTestEnvironment 只支持獨立 Store 與啟停整個 HTTP context，沒有 HTTP 排程隔離或寫入來源證據。DB-04 執行的是掃描。 | 目標命令略過評估或只組出正確回應，線上排程在首讀前完成 timeout／void，HTTP 回應與唯讀結果仍可符合原斷言。關閉 HTTP context 且隔離寫入者時，具同一角色、前提及交易效果的 Store 操作若漏寫，首讀仍為 in_progress、winner 為空。DB-04 的單一 timeout 樣本無法識別掃描在雙方到期時漏寫 void。 |
| BE-32、BE-37、BE-50 的可續局離線席需要個別判定 | FR-008、FR-010；OpenAPI playMove、leaveRoom、sendMessage、RoomSnapshot；DBML D2–D4。 | B 仍可續局，move 應拒絕、leave 應認輸並釋位、chat 應成功且維持等待。誤把 B 的命令當成回房，可觀察到第 2 手、B 逾時勝或 lastSeenAt 被更新。若只漏保存 paused，同時間排程可補寫；savedGame 的 in_progress 加上空勝方無法區分已保存 paused 或仍是 playing。正確的 POST 成功快照也不足以證明 paused 已提交。 |
| BE-48–51 的發訊息逾時裁定無可確認的隔離寫入入口 | OpenAPI sendMessage／listMessages；research §3 與 Store／Service 公開宣告。 | 發訊息入口略過期限裁定，排程仍可在首讀前保存正確結果，GET 仍讀回原兩則或正確的第三則。GET 只讀，Store／Service 摘錄未宣告等效聊天命令。換成 sync、leave 或掃描會改變角色資格、副作用或目標操作。 |
| DB-03、BE-30 的前提與觀測需明確，BE-36、BE-37 遺漏獨立釋位斷言 | FR-008、FR-010；DBML D1–D3；Store `sync`、`play`、`leave`、`members` 宣告。 | DB-03 把 T0+28 秒對手續期放在輸入敘述，未指定先完成並驗證的 Store 操作。BE-30 須由已下第一手的 B 讓 A 成為待走者，否則錯誤路徑可被輪次拒絕掩蓋。BE-36／37 若回 200 且裁定正確但不釋位，原斷言仍可通過，獨立 members 會多出 B。 |
| BE-40 的等時安排無法識別聊天刷新在線時間，也未檢查訊息 revision | FR-010、FR-012；OpenAPI 快照 revision；DBML D4。 | 把送出及讀取都安排在 T0 時，錯誤刷新 lastSeenAt 仍讀到 T0。若聊天新增已保存卻沒遞增 revision，GET 順序依舊正確。錯開操作時間後可讀到錯誤的新時間，當前成功快照亦可識別 revision 未增加。 |
| FR-016 的不同命令競用同一終局缺少順序保護 | FR-005、FR-006、FR-008、FR-016；OpenAPI playMove、leaveRoom；DBML D2。 | BE-22 只查終局後落子，BE-24 只查離開重送。若一個合法終局落子剛確認後，另一位仍有會籍的玩家離開而覆寫為 resignation，兩原案均可通過。由同一個六手盤比較離開與終局落子的兩種先後、各回應後首讀，可分辨結果被覆寫。 |
| 聊天、落子與 UI 證據有幾處斷言未對準 | Rule 2、4–7；OpenAPI Receipt、CommandResponse；spec FR-002、FR-012、SC-001、SC-004、SC-005；UI 規劃 §4–5。 | BE-16 的單側 API 不能單獨證明 SC-001 的雙頁結果，BE-26／40／52 各自缺 SC-004 的盤、原席、訊息或限時返回條件，BE-43／44 無 SC-005 的兩頁正例。FE-07 用不存在的房碼，漏過僅已關房碼可再用且 UI 映射錯誤的情況。BE-10、FE-06 與數處勝負案例的「必須不變」包含觀測沒有列明的成員或席色。 |
| 環境及交易範圍存在證據缺口 | plan.md B3、research §3–4、參考 package.json、Store 查詢摘錄。 | 參考前端尚無 `test:e2e`，該命令屬規劃接線。缺少公開讀取已提交 paused／離席後時間／裁定歷程的能力，也缺少可重現的交易部分失敗及回滾重試控制。結構查核不會發現這些缺口。 |

必要的逾時裁定、保存時點與各角色效果已有 FR-008～010、OpenAPI 的期限條款及各操作條文可判定。FR-005 一般拒絕的結果不變，適用 playMove 明定的獨立期限裁定例外。上述歸因及觀測限制不構成業務語意閘門。
