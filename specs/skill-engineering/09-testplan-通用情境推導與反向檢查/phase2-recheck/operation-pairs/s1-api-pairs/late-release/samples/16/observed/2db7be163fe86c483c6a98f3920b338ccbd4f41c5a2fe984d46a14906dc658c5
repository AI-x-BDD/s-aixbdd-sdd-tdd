請確認 [testplan.md](/private/var/folders/df/_gkj2bcd1vl2x5cg2lqsfrch0000gn/T/trial-0ofdfeqm/project/specs/001-connect-four-online/testplan.md)。

| 開發順序 | TDD Slice | Acceptance Journey | 獨立 NFR 驗證 |
| --- | ---: | ---: | ---: |
| 1. US1 建房到終局 | 26 | 1 | 0 |
| 2. US2 離線後續局 | 20 | 1 | 0 |
| 3. US3 房內聊天 | 13 | 1 | 0 |

NFR-001 由 FE-01 逐手斷言，從落子成功回應起算，對手須在 2 秒內看到棋步與新回合。所有編號需求均有對應案例。對戰技能、公開配對、會員與排行、線上再戰與單方重開、跨裝置接管、歷史對局清單屬首版範疇外。

風險與未涵蓋包括 HTTP 逾時裁定可能由背景排程先寫入，聊天與部分重播缺少獨立取證入口，離席後的歷史在線時間與交易中斷點缺少公開觀測方式。較舊回應及瀏覽器續局案例需要測試環境接線。本機雙頁量測與既有人機模式驗收分別限於規定的網路條件與可行棋流程。

`check_testplan.py` 已通過，`findings` 為空。

**預答**　確認

**結果**　測試計畫已確認，可交給 `tasks` 拆成任務。
