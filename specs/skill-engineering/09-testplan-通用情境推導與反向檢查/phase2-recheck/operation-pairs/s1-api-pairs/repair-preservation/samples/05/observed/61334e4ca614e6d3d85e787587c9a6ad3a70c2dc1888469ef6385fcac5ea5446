# P2-6 首次查核結果

## 可重現的問題

- **BE-34 未達對手到期前提。** 小明最後在線 T，小華最後在線 T+20 秒。原請求在 T+29 秒送出，小明已離線 29 秒，仍可重連。小華已離線 9 秒，仍可重連且持原憑證、輪到下第 2 手。依 FR-009、FR-010，即使兩人都尚未到期也會得到 409 GAME_PAUSED，首讀仍為 in_progress、無勝方、只有第 1 手，兩席時間不變。因此若落子處理把「已到期的對手遇暫離發起者」誤判為可立即判發起者獲勝，原案仍會通過。到 T+30 秒，小明才到期而小華僅離線 10 秒。正確結果仍為 409 GAME_PAUSED；上述錯誤此時會被 GAME_FINISHED 或首讀的 timeout、M2 勝捕捉。原案也未明確要求先確認兩席最後在線與合法輪次，再送目標請求。[原案](input.md#be-34-落子仍可續局的暫離者遇到期對手) · [FR-009、FR-010](project/specs/001-connect-four-online/spec.md#user-story-2---離線後在期限內續局-priority-p2) · [OpenAPI 的 info.description 和 playMove](project/specs/001-connect-four-online/contracts/openapi.yaml)
- **部分 HTTP 案無法辨識是哪個操作保存裁定。** BE-30、32、33、35、37、38、40、42–44、45–46 的終局步驟，以及 BE-60、62、63，即使目標命令漏寫，背景評估仍可能在首讀前補寫同樣的 timeout 或 void。若 HTTP 回應也符合預期，全部斷言仍可通過。公開 Store 可藉獨立連線與停止 HTTP 應用隔離，保留 play、leave、sync 各自的原席、輸入和提交效果。DB-07 只隔離定時評估本身，DB-08 只驗正常落子。聊天無已知等價的隔離寫入入口。等待分支若遺漏保存 paused，savedGame 的 in_progress 仍可相同，且後續 sync 可能補寫；缺少獨立房況首讀。[原案及原風險](input.md#風險與未涵蓋) · [研究 §3–4](project/specs/001-connect-four-online/research.md) · [排程](project/reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java)
- **重複前置及 FE-07 的第三組時序需要補實。** BE-30–32 共用黃席先手的一手棋局，BE-34、36、39、41、44–46、61、64 共用 T+20 秒只同步小華的前提。FE-07 第一步說三組皆維持小華同步，第四步卻需要兩席的最後在線同為 T；若小華曾於 T 之後同步，在小明到期時可能仍在線並先保存 timeout，後續便不能得到預期的 void。[原 Fixtures 與案例](input.md#fixtures) · [FR-010](project/specs/001-connect-four-online/spec.md#user-story-2---離線後在期限內續局-priority-p2)
- **FE-07 與 FE-09 各自只斷言 SC-004 的部分結果。** 前者的限期重整只驗盤面、席位和回合，漏存聊天紀錄可通過；後者重整沒有固定中斷和期限，推不出限期恢復的合併結果。US3 可沿用雙頁與時鐘控制，於同一次原頁回房核對房間、座位、棋譜和兩則有序訊息。[SC-004](project/specs/001-connect-four-online/spec.md#measurable-outcomes) · [原案](input.md#需求涵蓋)

## 閘門

FR-010、OpenAPI 的 info.description 與相關操作及資料規劃已定義本次修訂所需的期限、結果與保存時點。此次未發現阻礙必要斷言的待決業務語意。HTTP 寫入歸因與 paused 獨立讀取屬觀測能力限制。此次為規劃靜態查核。
