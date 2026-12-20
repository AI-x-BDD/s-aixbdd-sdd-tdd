# 首次查核結果

查核對象為 input.md 全文，依專案 testplan 的 Rule 1–8、001 規格、介面盤點、OpenAPI、資料模型、UI 計畫、研究與參考宣告。原稿的本機格式查核輸出為 `{"findings":[]}`。四種連四欄序的首勝分別在第 7、7、13、13 手，BE-17 的 42 手無連四，BE-18 直到第 42 手才連四。BE-38 的上限樣本為 100 個 Unicode 碼位，BE-39 的超長樣本為 101 個。

| 原稿位置 | 依據 | 可通過原斷言的最小錯誤與可觀測差異 |
| --- | --- | --- |
| BE-21–30 | Rule 3–4、FR-010、OpenAPI info.description、research §3–4、OnlinePresenceScheduler、OnlineRoomStore 宣告 | 落子或離開漏做期限評估，但排程先保存 timeout 或 void，原 HTTP 回應及首個 SELECT 仍可正確。只啟動 Store 時，漏寫者留下 in_progress／無勝方。等待分支也可能正確拒絕卻漏存 paused，savedGame 只讀到原本的 in_progress。成功離房案件容許席位仍存在，漏釋放可用 members 的席位清單辨識。 |
| DB-05、BE-31 | Rule 4、FR-009、OpenAPI playMove、syncRoom | 同步先寫 paused，之後落子只讀舊的 paused，落子漏評估仍通過。讓在線當前玩家在對手達 5 秒且從未被評估時操作，提前接受的錯誤會多一手。DB-05 的 members 通道也讀不到它宣稱不變的棋步。 |
| BE-34、FE-07、FE-09 與 assessRooms seam | Rule 3–4、6、FR-010、plan.md B3、research §3–4 | 已保存 void 後再同步、或排程先補寫，都掩蓋首次同步漏裁定。反過來，排程完全不工作也可能由輪詢補寫。隔離執行首次同步與定時評估可分別看出仍保存 in_progress、錯誤續期、或錯誤勝方。小華最後在線 T+1 時，小明在 T+30 到期，回來與繼續等到 T+31 是不同事件，分別應有 timeout 與 void。 |
| BE-44–48 | Rule 3–4、FR-010、OpenAPI sendMessage／listMessages、research §3–4 | 聊天直接回正確拒絕或允許訊息寫入，排程補做裁定後首讀仍可通過。公開宣告未提供保留聊天授權與提交效果的獨立入口。BE-46 列出無有效席位可用的 GET，錯誤若暗中多保存第 3 筆，403 及拒絕回應本身無法識別。 |
| BE-37 | Rule 4、6、FR-016、OpenAPI playMove／leaveRoom | 判定欄只看保存手數並提供條件式檢查。最後一手先成功卻被第二個動作改寫，以及先離開後誤收終手，可用兩個有先後證據的順序獨立驗證。併發終態只足以驗合法結果組合，不能證明處理順序。 |
| FE-02、FE-06 | Rule 4、7、8、FR-004、NFR-001、UI §3.4–5 | FE-02 未指定別房回應的 revision 與盤面，可能只因版本較低而通過。錯把高版本別房回應當成本房時，畫面會顯示別房盤面。FE-06 先重複建房前置，與雙頁可落子空盤共用步驟；改用同一 fixture，保留單次 2 秒斷言。 |
| DB-01–03、BE-14、FE-03 | Rule 2、4、7–8、Store 宣告 | registerRoom 缺暱稱參數，joinRoom 用省略參數，ready 缺摘要與時間。BE-14 所需直連四裁定晚到 BE-16 才驗證。FE-03 未寫已關房的建立及離房步驟。差異是測試開發當下無法依欄位重建相同前提。 |
| BE-38–39、FE-09 | Rule 4、6–7、spec FR-012–013 與 Assumptions、OpenAPI sendMessage、UI §4–5 | 對 99 字錯拒、等候房禁聊，或拒絕無效訊息卻沒有對應提示，都可能不影響原有效棋局的排序斷言。FE-09 的作廢文案後多寫一個右引號。 |

期限與裁定時點可由 FR-009、FR-010 及 OpenAPI 全域描述決定。首次保存的房間狀態、發訊缺乏隔離入口、排程與 HTTP 的寫入來源屬觀測或控制限制。未發現須由上游先決定才能寫下必要業務斷言的閘門。
