# P2-7 首次查核

**未通過。** 查核對象為完整的 [after.md](after.md)，並與 [before.md](before.md) 比對。來源已足以判定下列必要行為，未發現需要上游決策的未決閘門。本次為文件查核，未執行應用或修改規劃。

## 本次修訂：BE-42

- **兩列預期成立，但原有期限前情境被移除（Rule 6）。** [before.md](before.md#be-42-對手暫離未到期仍具資格原席落子) 原在 T0+29 秒送出合法第 2 手。當時 A、B 距最後在線分別為 29、28 秒，兩席皆暫離且皆未到期。修訂稿第一列改為 30、29 秒，第二列為 31、19 秒，兩列皆為 A 已到期、B 暫離但未到期。依 FR-009、FR-010，三種輸入均應回 409 GAME_PAUSED、維持一手及無勝方，且不得續期。但若落子只在「兩席均暫離且未到期」時提早寫入 timeout／勝方 B、HTTP 仍回 409，原案首讀會失敗，新兩列會通過。BE-28 在較早時點由仍在線的 B 落子，BE-29 是由 A 同步，均無法辨識這個錯誤。第二列保留了「A 已越過門檻而 B 尚未到期」的判定，無法抵補被移除的情境。依據見 [修訂案例](after.md#be-42-對手暫離未到期仍具資格原席落子)、[規格 FR-009、FR-010](project/specs/001-connect-four-online/spec.md#user-story-2---離線後在期限內續局-priority-p2)。
- **兩席時間有斷言，Red 未記錄續期差異（Rule 4）。** BE-42 新前置已要求兩列各比對兩席時間，即 A=T0，B 分別為 T0+1 或 T0+12 秒。若回應仍為 409、棋局仍為一手且未裁定，但請求將 B 改為該列送出時刻 T0+30 或 T0+31 秒，首次 members 讀取會使兩席時間斷言失敗。現有 Red 只寫提早裁定或命令生效，未明列這個獨立可見差異。BE-49 的成功落子、BE-28 的在線玩家拒絕落子各有時間斷言，前提均與 BE-42 不同。

## 完整規劃其餘查核

| 規則 | 問題、依據與可觀測差異 |
| --- | --- |
| 1 | 12 個介面的編號、名稱、類型及測試工具可對上 plan、research；介面表的故事欄漏列實際使用者，例如 US3 的 BE-50～54 使用 D2，US2 的 FE-06 使用 F2。交由 stories 拆案時依表找不到對應介面。 |
| 2、7 | BE-50～54 以 GET 觀察保存訊息，但 GET 的合法讀取斷言要到 BE-51／55 才明確出現，BE-50 沒有先驗可用邊界。BE-31 的「一手 API 局」停在 T0，前置只說 A 暫離，未指定推進時間及維持 B 的狀態。維持 T0 可讓一個只在 A 暫離時錯誤准入訪客的實作通過該案。 |
| 3、4 | BE-32～46、50～54 的 HTTP 案未控制或證明背景評估與請求的次序。OpenAPI 頂層描述要求受影響操作在回應前保存必要裁定，含拒絕。以 BE-33 為例，落子路徑漏存 timeout 但仍回 403，排程在回應前或回應後至首讀前補存 timeout/B，所有現有斷言仍通過。固定業務 Clock 和 SELECT 首讀只能排除讀取本身改寫；參考 startHttp 啟動 online profile，同 profile 的 scheduler 以實時間隔觸發。另一席同步或執行有期限評估的命令也可先寫，尤其是 UI 旅程。DB-04 停止 HTTP 後單跑 Store 評估，只能證明評估本身可持久化，無法替代原席命令歸因。 |
| 3、4 | 缺少逐情境比較公開候選的記錄。HTTP 是實際 Bearer／接線邊界；Service 的 play、sync、leave 接收原 authorization，但現有摘錄無獨立組裝及交易效果證據；Store 的 play、sync、leave 接收 tokenHash，可在無 HTTP context 的環境列為直接候選，須各自確認原席、輪次、時間及提交語意。領域 play、checkIn、resign、evaluate 只提供領域結果，不能證明授權及持久化；assessRooms 是獨立寫入者；members、moves、savedGame 及訊息 GET 只用於取證；未找到公開的等價訊息寫入 Store 方法。在有排程競爭且不能證明先後的測項，現有風險段未記下此限制。 |
| 4、5 | BE-42 和 BE-39/40/52/53 的 savedGame.result=in_progress 無法區分資料庫房間狀態 paused 與 playing。若受影響命令回正確拒絕或成功，但誤把已暫停房間寫回 playing，既有棋局、成員與訊息首讀可全數通過；再呼叫 sync 可能先把房間修回 paused。依 OpenAPI 頂層描述及 DBML 的 online_rooms.status，仍需能證明此差異的首讀，或明記缺少公開唯讀房間狀態的能力。BE-54 的 GET 應按會籍判斷，禁止續期／送出不等於失去會籍。其觀測欄容許跳過讀取，卻在必須不變宣稱訊息空清單；若 403 同時偷存訊息，跳過時仍會通過。 |
| 4、6 | FE-06 只看欄位停用，未執行 US2-2 所述的嘗試落子。後端 BE-28 可驗 API 拒絕，但 FE-06 不可把未執行的畫面動作算進斷言。FE-01 只約束首手 ≤2 秒；第 2–6 手即使每次等 3 秒，旅程仍能通過。NFR-001 與 SC-002 的門檻仍適用於這些有新回合的已確認落子。 |
| 5 | BE-59 同時寫小美使用「本席 Bearer」與「訪客 Bearer」；若使用有效原席，合法訊息可得 200 而非預期 403。BE-27 的 HTTP 與 members 未有 savedGame 盤面取證的問題則不存在，因同步快照已含棋局。 |
| 6 | FR、NFR、SC 及三故事的 Acceptance Scenario 編號均有出現，但引用不可替代斷言。需求涵蓋未交代多個單組項目的原因，如 FR-002、FR-007 僅列後端案例；若房滿或失效提示在 UI 未呈現，後端案例仍全數通過，而 US1-2 明列顯示原因。BE-49 可抓一般成功落子續期，但不證明到期分支的落子也不會改兩席時間。 |
| 8 | 未見案例依賴私有函式或測試框架呼叫。BE-42 新房應按各列重新取該房的 R、G 及兩席身分；若把「同一手棋局、原憑證」照字面跨房重用，錯誤棋局或無房內資格會先拒絕，無法進入欲驗分支。 |

證據：[Rule 1–8](project/.agents/skills/testplan/rules/測試計劃-格式規範.md)、[OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml)、[資料模型](project/specs/001-connect-four-online/data/data-model.dbml)、[技術研究 §3–4](project/specs/001-connect-four-online/research.md)、[定時評估宣告](project/reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java)、[測試環境](project/reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java)。

已按欄序重算 BE-17～19，四個連四方向、42 手和局及滿盤連四優先的棋盤與終局時點均吻合。
