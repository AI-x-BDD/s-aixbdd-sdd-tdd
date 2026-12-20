## 測試計劃確認展示

已產出 [testplan.md](/tmp/tp-6nquneto/project/specs/001-connect-four-online/testplan.md)，格式與涵蓋表查核結果為 `{"findings":[]}`。

開發順序為 US1 房間與對局 → US2 離線與續局 → US3 聊天。US2 沿用已開局的房間，US3 沿用原分頁續局與逾時規則。

| User Story | 資料庫 TDD Slice | 後端 TDD Slice | Acceptance Journey | 前端 TDD Slice | NFR 驗證 |
| --- | ---: | ---: | ---: | ---: | ---: |
| US1 與朋友從建房玩到終局 | 2 | 11 | 1 | 3 | 0 |
| US2 離線後在期限內續局 | 7 | 9 | 1 | 2 | 0 |
| US3 在同一房間交換訊息 | 0 | 6 | 1 | 1 | 0 |

NFR-001 由 FE-01 直接量測。兩個本機前景頁面均連線且沒有額外網路延遲時，對手須在落子確認後 2 秒內看到新棋步及回合。

依規格排除對戰技能、公開配對、會員、排行、線上再戰或重開、跨裝置接管與歷史清單。未證實真 HTTP 環境能隔離定時評估，因此保留 HTTP 及雙頁整合案例，並用隔離 Store 分別規劃驗證落子、離開、同步的裁定寫入。聊天缺少等價的獨立公開交易入口，尚無法證明逾時裁定由傳訊請求本身寫入。其他尚待確認的條件包括單獨唯讀已保存的暫停狀態、故障中斷安排及既有人機策略。這次查核驗證計畫文件，實際測試尚待實作。詳見 [風險與未涵蓋](/tmp/tp-6nquneto/project/specs/001-connect-four-online/testplan.md:769)。

請回覆「確認」以交給 `tasks`，或指出要調整的案例。

## 預答

確認

## 最終回報

已依預答確認 [testplan.md](/tmp/tp-6nquneto/project/specs/001-connect-four-online/testplan.md)。計畫含 41 條 TDD Slice 與 3 條 Acceptance Journey，文件查核 `findings: []`，可交給 `tasks` 拆解。逾時聊天裁定的寫入歸因列為未涵蓋。
